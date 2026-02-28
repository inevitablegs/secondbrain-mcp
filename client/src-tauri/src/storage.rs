/// Local storage utilities for offline caching.
/// Uses the Tauri FS plugin for persistent local storage.

use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
pub struct CachedItem {
    pub key: String,
    pub data: serde_json::Value,
    pub cached_at: String,
    pub ttl_seconds: u64,
}

/// Check if a cached item is still valid
pub fn is_valid(item: &CachedItem) -> bool {
    if let Ok(cached_at) = chrono::DateTime::parse_from_rfc3339(&item.cached_at) {
        let now = chrono::Utc::now();
        let age = now.signed_duration_since(cached_at);
        return age.num_seconds() < item.ttl_seconds as i64;
    }
    false
}
