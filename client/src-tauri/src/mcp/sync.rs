/// Periodic background sync — health checks, offline queue flush.

use super::client::McpClient;
use crate::state::SharedState;
use std::sync::Mutex;
use std::time::Duration;
use tokio::time;

/// Spawns a background task that periodically checks server health.
pub fn spawn_health_check(
    mcp: &Mutex<McpClient>,
    state: &Mutex<crate::state::AppState>,
) {
    // NOTE: In a real implementation we would pass Arc-wrapped values.
    // Tauri manages state lifetimes, so this is a stub for the architecture.
    // The actual health polling is done from the frontend via useInterval.
    let _ = (mcp, state);
}
