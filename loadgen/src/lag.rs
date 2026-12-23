//! Replication lag under write load. A writer updates random documents of `fz.text` at a fixed
//! rate. Once a second a probe inserts a document with a unique word and times how long, after
//! mongod acknowledged the insert, a search takes to find it.
use std::time::{Duration, Instant};

use bson::{Document, doc};
use mongodb::Client;
use rand::rngs::SmallRng;
use rand::{Rng, SeedableRng};
use tokio::task::JoinHandle;

use crate::command::parse;
use crate::grpc::{Connection, Endpoint, is_ok};

const TOKEN: &str = "__TOKEN__";

#[derive(clap::Args)]
pub struct Args {
    /// Connection string of mongod, with credentials.
    #[arg(long)]
    mongod: String,
    /// The search query in extended JSON, with __TOKEN__ where the probe's word goes.
    #[arg(long)]
    query: String,
    #[arg(long, default_value_t = 50)]
    probes: u32,
    #[arg(long, default_value_t = 1000)]
    writes_per_sec: u32,
    /// The writer updates documents with `_id` from 0 to this number.
    #[arg(long, default_value_t = 1_000_000)]
    docs: u32,
    #[arg(long, default_value_t = 5)]
    warm_secs: u64,
}

pub async fn run(endpoint: &Endpoint, args: Args) -> anyhow::Result<String> {
    let client = Client::with_uri_str(&args.mongod).await?;
    let db = client.database("fz");
    let (stop_tx, stop_rx) = tokio::sync::watch::channel(false);
    let writer: JoinHandle<anyhow::Result<u64>> =
        tokio::spawn(write(db.clone(), args.writes_per_sec, args.docs, stop_rx));
    tokio::time::sleep(Duration::from_secs(args.warm_secs)).await;
    let connection = endpoint.connect().await?;
    let mut lags = Vec::new();
    let started = Instant::now();
    for probe in 0..args.probes {
        let begun = Instant::now();
        lags.push(
            measure(
                &db,
                &connection,
                &args.query,
                &format!("probe{probe}x{}", started.elapsed().as_millis()),
            )
            .await?,
        );
        tokio::time::sleep(Duration::from_secs(1).saturating_sub(begun.elapsed())).await;
    }
    let elapsed = started.elapsed().as_secs_f64();
    stop_tx.send(true)?;
    let writes = writer.await??;
    db.collection::<Document>("text")
        .delete_many(doc! {"_id": {"$type": "string"}})
        .await?;
    lags.sort_by(f64::total_cmp);
    Ok(serde_json::json!({
        "probes": lags.len(),
        "p50_s": lags.get(lags.len() / 2),
        "max_s": lags.last(),
        "writes_per_s": writes as f64 / (elapsed + args.warm_secs as f64),
    })
    .to_string())
}

/// Inserts the probe and polls, about every millisecond, until a search finds it. Gives seconds.
async fn measure(
    db: &mongodb::Database,
    connection: &Connection,
    query: &str,
    token: &str,
) -> anyhow::Result<f64> {
    let search = parse(&query.replace(TOKEN, token))?;
    db.collection::<Document>("text")
        .insert_one(doc! {"_id": token, "body": token, "title": "p"})
        .await?;
    let acknowledged = Instant::now();
    while acknowledged.elapsed() < Duration::from_secs(60) {
        let reply = connection.search(&search).await?;
        if is_ok(&reply) && reply.to_string().contains(token) {
            return Ok(acknowledged.elapsed().as_secs_f64());
        }
        tokio::time::sleep(Duration::from_millis(1)).await;
    }
    anyhow::bail!("probe {token} not found in 60 s")
}

/// Every 100 ms sends one update command with a tenth of the per-second writes. Gives the count.
async fn write(
    db: mongodb::Database,
    per_sec: u32,
    docs: u32,
    mut stop: tokio::sync::watch::Receiver<bool>,
) -> anyhow::Result<u64> {
    let mut rng = SmallRng::seed_from_u64(7);
    let mut tick = tokio::time::interval(Duration::from_millis(100));
    tick.set_missed_tick_behavior(tokio::time::MissedTickBehavior::Delay);
    let mut written = 0u64;
    loop {
        tokio::select! {
            _ = tick.tick() => {}
            _ = stop.changed() => return Ok(written),
        }
        let updates: Vec<Document> = (0..per_sec / 10)
            .map(|_| doc! {"q": {"_id": rng.random_range(0..docs)}, "u": {"$set": {"body": words(&mut rng, 12), "rating": rng.random::<f64>() * 10.0}}})
            .collect();
        written += u64::try_from(updates.len())?;
        db.run_command(doc! {"update": "text", "updates": updates, "ordered": false})
            .await?;
    }
}

/// Words from the same vocabulary as the generated documents (see bench/gen.js).
fn words(rng: &mut SmallRng, n: usize) -> String {
    (0..n)
        .map(|_| {
            let r = (rng.random::<f64>().powf(2.5) * 5000.0) as u32;
            format!(
                "w{}{}",
                base36(r),
                ["", "ing", "ed", "s"]
                    .get(r as usize % 4)
                    .copied()
                    .unwrap_or("")
            )
        })
        .collect::<Vec<_>>()
        .join(" ")
}

fn base36(mut n: u32) -> String {
    let mut digits = Vec::new();
    loop {
        digits.push(char::from_digit(n % 36, 36).unwrap_or('0'));
        n /= 36;
        if n == 0 {
            return digits.iter().rev().collect();
        }
    }
}

#[cfg(test)]
mod tests {
    use super::base36;

    #[test]
    fn base36_matches_javascript_to_string() {
        assert_eq!(base36(0), "0");
        assert_eq!(base36(35), "z");
        assert_eq!(base36(36), "10");
        assert_eq!(base36(4999), "3uv");
    }
}
