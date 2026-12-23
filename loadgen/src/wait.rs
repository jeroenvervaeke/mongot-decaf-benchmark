//! Polls a query until its reply shows a condition, for example that an index sees every document.
use std::time::{Duration, Instant};

use crate::command::Command;

use crate::command::to_json;
use crate::grpc::{Endpoint, is_ok};

pub struct Until {
    /// Text the reply, as relaxed extended JSON, must contain. Empty matches any reply with ok 1.
    pub contains: String,
    pub timeout: Duration,
    pub every: Duration,
}

impl Until {
    /// Returns, as JSON, the seconds until the first matching reply and that reply's end.
    pub async fn run(&self, endpoint: &Endpoint, query: &Command) -> anyhow::Result<String> {
        let started = Instant::now();
        let mut last = String::new();
        while started.elapsed() < self.timeout {
            // A server that is still starting may refuse the connection: that is a reason to retry.
            if let Ok(connection) = endpoint.connect().await
                && let Ok(reply) = connection.send(query).await
            {
                let matched = is_ok(&reply);
                last = to_json(reply);
                if matched && last.contains(&self.contains) {
                    let seconds = started.elapsed().as_secs_f64();
                    return Ok(
                        serde_json::json!({"seconds": seconds, "reply_end": tail(&last)})
                            .to_string(),
                    );
                }
            }
            tokio::time::sleep(self.every).await;
        }
        anyhow::bail!(
            "no matching reply in {:?}; the last was {}",
            self.timeout,
            tail(&last)
        )
    }
}

fn tail(text: &str) -> String {
    let chars: Vec<char> = text.chars().collect();
    chars.iter().skip(chars.len().saturating_sub(200)).collect()
}
