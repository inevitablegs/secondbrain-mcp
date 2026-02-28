/// Application state management for the Tauri backend.

use serde::{Deserialize, Serialize};
use std::sync::Mutex;

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct AppState {
    pub server_url: String,
    pub is_connected: bool,
    pub inference_provider: String,
}

impl Default for AppState {
    fn default() -> Self {
        Self {
            server_url: "http://localhost:8000".to_string(),
            is_connected: false,
            inference_provider: "unknown".to_string(),
        }
    }
}

pub type SharedState = Mutex<AppState>;
