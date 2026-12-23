//! Load client for the benchmark. It talks to mongot directly over its gRPC interface, the way
//! mongod does: every command is a BSON document in a gRPC message on the
//! `mongodb.BsonCommandService` service.
#![forbid(unsafe_code)]
#![deny(clippy::allow_attributes, clippy::allow_attributes_without_reason)]
#![cfg_attr(
    not(test),
    deny(
        clippy::unwrap_used,
        clippy::expect_used,
        clippy::panic,
        clippy::indexing_slicing,
        clippy::unimplemented,
        clippy::unreachable,
        clippy::let_underscore_must_use,
        clippy::let_underscore_future,
        clippy::map_err_ignore,
        clippy::dbg_macro,
        clippy::wildcard_enum_match_arm
    )
)]

mod command;
mod grpc;
mod lag;
mod load;
mod wait;

use std::time::Duration;

use clap::{Parser, Subcommand};

/// Load client for mongot benchmarks.
#[derive(Parser)]
struct Cli {
    /// Port of the mongot gRPC server on 127.0.0.1.
    #[arg(long, global = true, default_value_t = 28729)]
    port: u16,
    #[command(subcommand)]
    command: Command,
}

#[derive(Subcommand)]
enum Command {
    /// Sends one command (extended JSON on stdin) and prints the reply as extended JSON.
    Call {
        #[arg(long, value_enum, default_value_t = grpc::Method::Search)]
        method: grpc::Method,
    },
    /// Sends the queries on stdin (one extended JSON document per line) from CONC clients for
    /// WARM then SECS seconds, and prints the count, errors, p50, p99 and rate of the measured part.
    Load {
        #[arg(long, default_value_t = 1)]
        conc: usize,
        #[arg(long, default_value_t = 15)]
        secs: u64,
        #[arg(long, default_value_t = 3)]
        warm: u64,
    },
    /// Repeats the query on stdin until a reply has ok 1 and contains TEXT; prints the seconds.
    Wait {
        #[arg(long, default_value = "")]
        contains: String,
        #[arg(long, default_value_t = 7200)]
        timeout_secs: u64,
        #[arg(long, default_value_t = 50)]
        every_ms: u64,
    },
    /// Measures how long an inserted document takes to become searchable while a writer
    /// updates documents at a fixed rate.
    Lag(lag::Args),
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let cli = Cli::parse();
    let endpoint = grpc::Endpoint::localhost(cli.port);
    let output = match cli.command {
        Command::Call { method } => {
            command::call(&endpoint, method, &command::from_stdin()?).await?
        }
        Command::Load { conc, secs, warm } => {
            let queries = command::all_from_stdin()?;
            load::run(
                &endpoint,
                queries,
                conc,
                Duration::from_secs(warm),
                Duration::from_secs(secs),
            )
            .await?
        }
        Command::Wait {
            contains,
            timeout_secs,
            every_ms,
        } => {
            let query = command::from_stdin()?;
            let wait = wait::Until {
                contains,
                timeout: Duration::from_secs(timeout_secs),
                every: Duration::from_millis(every_ms),
            };
            wait.run(&endpoint, &query).await?
        }
        Command::Lag(args) => lag::run(&endpoint, args).await?,
    };
    println!("{output}");
    Ok(())
}
