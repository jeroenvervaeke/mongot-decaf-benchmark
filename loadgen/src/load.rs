//! Closed-loop load: every client sends its next query as soon as the previous one replied.
use std::sync::Arc;
use std::time::{Duration, Instant};

use crate::command::Command;

use crate::grpc::{Endpoint, is_ok};

/// What one client saw in the measured part of the run.
#[derive(Default)]
struct Seen {
    latencies_us: Vec<u64>,
    errors: u64,
    error_sample: Option<String>,
}

pub async fn run(
    endpoint: &Endpoint,
    queries: Vec<Command>,
    conc: usize,
    warm: Duration,
    secs: Duration,
) -> anyhow::Result<String> {
    anyhow::ensure!(!queries.is_empty(), "no queries on stdin");
    let queries = Arc::new(queries);
    let start = Instant::now();
    let (from, until) = (start + warm, start + warm + secs);
    let clients: Vec<_> = (0..conc)
        .map(|client| {
            let (endpoint, queries) = (endpoint.clone(), queries.clone());
            // Clients start at different places in the query list so they do not send the same query at once.
            tokio::spawn(async move {
                client_loop(&endpoint, &queries, client * 7919, from, until).await
            })
        })
        .collect();
    let mut all = Seen::default();
    for client in clients {
        let seen = client.await??;
        all.latencies_us.extend(seen.latencies_us);
        all.errors += seen.errors;
        all.error_sample = all.error_sample.or(seen.error_sample);
    }
    all.latencies_us.sort_unstable();
    let count = all.latencies_us.len();
    Ok(serde_json::json!({
        "conc": conc,
        "count": count,
        "errors": all.errors,
        "p50_us": percentile(&all.latencies_us, 0.50),
        "p99_us": percentile(&all.latencies_us, 0.99),
        "qps": count as f64 / secs.as_secs_f64(),
        "error_sample": all.error_sample.unwrap_or_default(),
    })
    .to_string())
}

async fn client_loop(
    endpoint: &Endpoint,
    queries: &[Command],
    first: usize,
    from: Instant,
    until: Instant,
) -> anyhow::Result<Seen> {
    let connection = endpoint.connect().await?;
    let mut seen = Seen::default();
    for query in queries.iter().cycle().skip(first % queries.len()) {
        let sent = Instant::now();
        if sent >= until {
            break;
        }
        let reply = connection.send(query).await;
        let elapsed = sent.elapsed();
        if sent < from {
            continue;
        }
        match reply {
            Ok(reply) if is_ok(&reply) => {
                seen.latencies_us.push(u64::try_from(elapsed.as_micros())?)
            }
            Ok(reply) => seen.fail(reply.to_string()),
            Err(error) => seen.fail(error.to_string()),
        }
    }
    Ok(seen)
}

impl Seen {
    fn fail(&mut self, why: String) {
        self.errors += 1;
        self.error_sample
            .get_or_insert_with(|| why.chars().take(300).collect());
    }
}

/// The nearest-rank percentile of sorted values, 0 when there are none.
fn percentile(sorted: &[u64], p: f64) -> u64 {
    let rank = (sorted.len() as f64 * p).ceil() as usize;
    sorted.get(rank.saturating_sub(1)).copied().unwrap_or(0)
}

#[cfg(test)]
mod tests {
    use super::percentile;

    #[test]
    fn percentile_is_nearest_rank() {
        let values: Vec<u64> = (1..=100).collect();
        assert_eq!(percentile(&values, 0.50), 50);
        assert_eq!(percentile(&values, 0.99), 99);
        assert_eq!(percentile(&[7], 0.99), 7);
        assert_eq!(percentile(&[], 0.5), 0);
    }
}
