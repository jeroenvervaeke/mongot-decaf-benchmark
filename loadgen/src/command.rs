//! Commands as the benchmark scripts pass them: extended JSON, one document per line.
use std::io::BufRead;

use bson::{Bson, Document};
use bytes::Bytes;

use crate::grpc::{Endpoint, Method};

/// A command as BSON bytes, with the mongot method it goes on.
#[derive(Clone)]
pub struct Command {
    pub method: Method,
    pub body: Bytes,
}

/// Parses one line of extended JSON into a command.
pub fn parse(line: &str) -> anyhow::Result<Command> {
    let value: serde_json::Value = serde_json::from_str(line)?;
    let Bson::Document(document) = Bson::try_from(value)? else {
        anyhow::bail!("a command must be a document");
    };
    let name = document
        .keys()
        .next()
        .ok_or_else(|| anyhow::anyhow!("an empty command"))?;
    Ok(Command {
        method: Method::for_command(name)?,
        body: Bytes::from(document.to_vec()?),
    })
}

pub fn from_stdin() -> anyhow::Result<Command> {
    all_from_stdin()?
        .into_iter()
        .next()
        .ok_or_else(|| anyhow::anyhow!("no command on stdin"))
}

pub fn all_from_stdin() -> anyhow::Result<Vec<Command>> {
    std::io::stdin()
        .lock()
        .lines()
        .filter(|line| line.as_ref().map_or(true, |l| !l.trim().is_empty()))
        .map(|line| parse(&line?))
        .collect()
}

/// The reply as relaxed extended JSON, which the scripts can read with any JSON parser.
pub fn to_json(reply: Document) -> String {
    Bson::Document(reply).into_relaxed_extjson().to_string()
}

pub async fn call(endpoint: &Endpoint, command: &Command) -> anyhow::Result<String> {
    Ok(to_json(endpoint.connect().await?.send(command).await?))
}
