//! The gRPC transport: raw BSON messages on `mongodb.BsonCommandService`.
use bson::{Bson, Document, doc};

use crate::command::Command;
use bytes::{Buf, BufMut, Bytes};
use tokio_stream::StreamExt;
use tonic::codec::{Codec, DecodeBuf, Decoder, EncodeBuf, Encoder};
use tonic::transport::Channel;
use tonic::{Request, Status};

/// Where mongot listens.
#[derive(Clone)]
pub struct Endpoint(String);

impl Endpoint {
    pub fn localhost(port: u16) -> Self {
        Self(format!("http://127.0.0.1:{port}"))
    }

    /// Opens one HTTP/2 connection. Each command then runs on its own stream of it.
    pub async fn connect(&self) -> anyhow::Result<Connection> {
        let channel = tonic::transport::Endpoint::from_shared(self.0.clone())?
            .connect()
            .await?;
        Ok(Connection(channel))
    }
}

/// The service methods the benchmark uses. `search` and `vectorSearch` are bidirectional
/// streams, `manageSearchIndex` is unary.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Method {
    Search,
    VectorSearch,
    ManageSearchIndex,
}

impl Method {
    /// The method for a command, named by the command's first field, as mongot's methods are.
    pub fn for_command(name: &str) -> anyhow::Result<Self> {
        match name {
            "search" => Ok(Method::Search),
            "vectorSearch" => Ok(Method::VectorSearch),
            "manageSearchIndex" => Ok(Method::ManageSearchIndex),
            other => anyhow::bail!("no mongot method for the command {other:?}"),
        }
    }

    fn path(self) -> http::uri::PathAndQuery {
        http::uri::PathAndQuery::from_static(match self {
            Method::Search => "/mongodb.BsonCommandService/search",
            Method::VectorSearch => "/mongodb.BsonCommandService/vectorSearch",
            Method::ManageSearchIndex => "/mongodb.BsonCommandService/manageSearchIndex",
        })
    }
}

#[derive(Clone)]
pub struct Connection(Channel);

impl Connection {
    /// Sends a command on its method and returns the reply.
    pub async fn send(&self, command: &Command) -> anyhow::Result<Document> {
        match command.method {
            Method::Search | Method::VectorSearch => self.stream(command).await,
            Method::ManageSearchIndex => self.unary(command).await,
        }
    }

    /// Sends a query on a new stream and returns the first reply. When that reply leaves a cursor
    /// open, the cursor is killed on the same stream.
    async fn stream(&self, command: &Command) -> anyhow::Result<Document> {
        let mut grpc =
            tonic::client::Grpc::new(self.0.clone()).max_decoding_message_size(usize::MAX);
        grpc.ready().await?;
        let (tx, rx) = tokio::sync::mpsc::channel(2);
        tx.send(command.body.clone()).await?;
        let mut replies = grpc
            .streaming(
                Request::new(tokio_stream::wrappers::ReceiverStream::new(rx)),
                command.method.path(),
                RawBson,
            )
            .await?
            .into_inner();
        let reply = Document::from_reader(
            replies
                .next()
                .await
                .ok_or_else(|| anyhow::anyhow!("stream ended without a reply"))??
                .as_ref(),
        )?;
        if let Some(kill) = kill_cursors(&command.body, &reply)? {
            tx.send(Bytes::from(kill.to_vec()?)).await?;
            replies
                .next()
                .await
                .ok_or_else(|| anyhow::anyhow!("stream ended before killCursors replied"))??;
        }
        Ok(reply)
    }

    async fn unary(&self, command: &Command) -> anyhow::Result<Document> {
        let mut grpc =
            tonic::client::Grpc::new(self.0.clone()).max_decoding_message_size(usize::MAX);
        grpc.ready().await?;
        let reply = grpc
            .unary(
                Request::new(command.body.clone()),
                command.method.path(),
                RawBson,
            )
            .await?
            .into_inner();
        Ok(Document::from_reader(reply.as_ref())?)
    }
}

fn kill_cursors(command: &Bytes, reply: &Document) -> anyhow::Result<Option<Document>> {
    let id = reply
        .get_document("cursor")
        .ok()
        .and_then(|c| c.get_i64("id").ok())
        .unwrap_or(0);
    if id == 0 {
        return Ok(None);
    }
    let sent = Document::from_reader(command.as_ref())?;
    let collection = sent
        .get_str("search")
        .or_else(|_| sent.get_str("vectorSearch"))?;
    Ok(Some(
        doc! {"killCursors": collection, "cursors": [id], "$db": sent.get_str("$db")?},
    ))
}

/// Whether a reply says `ok: 1`, which mongot may send as an int or a double.
pub fn is_ok(reply: &Document) -> bool {
    let ok = reply.get("ok");
    ok.and_then(Bson::as_f64) == Some(1.0)
        || ok.and_then(Bson::as_i32) == Some(1)
        || ok.and_then(Bson::as_i64) == Some(1)
}

/// A codec that passes the message bytes through: they are BSON documents.
#[derive(Clone, Copy, Default)]
struct RawBson;

impl Codec for RawBson {
    type Encode = Bytes;
    type Decode = Bytes;
    type Encoder = RawBson;
    type Decoder = RawBson;

    fn encoder(&mut self) -> RawBson {
        RawBson
    }

    fn decoder(&mut self) -> RawBson {
        RawBson
    }
}

impl Encoder for RawBson {
    type Item = Bytes;
    type Error = Status;

    fn encode(&mut self, item: Bytes, dst: &mut EncodeBuf<'_>) -> Result<(), Status> {
        dst.put(item);
        Ok(())
    }
}

impl Decoder for RawBson {
    type Item = Bytes;
    type Error = Status;

    fn decode(&mut self, src: &mut DecodeBuf<'_>) -> Result<Option<Bytes>, Status> {
        Ok(Some(src.copy_to_bytes(src.remaining())))
    }
}
