/// Tauri commands exposed to the frontend via invoke().

use tauri::State;
use crate::state::SharedState;
use super::client::{McpClient, ToolCallRequest};
use serde_json::Value;
use std::sync::Mutex;

pub type SharedMcp = Mutex<McpClient>;

#[tauri::command]
pub async fn check_health(mcp: State<'_, SharedMcp>) -> Result<bool, String> {
    let client = mcp.lock().map_err(|e| e.to_string())?;
    client.health().await.map_err(|e| e.to_string())
}

#[tauri::command]
pub async fn list_tools(mcp: State<'_, SharedMcp>) -> Result<Value, String> {
    let client = mcp.lock().map_err(|e| e.to_string())?;
    let tools = client.list_tools().await.map_err(|e| e.to_string())?;
    serde_json::to_value(&tools).map_err(|e| e.to_string())
}

#[tauri::command]
pub async fn call_tool(
    mcp: State<'_, SharedMcp>,
    name: String,
    arguments: Value,
) -> Result<Value, String> {
    let client = mcp.lock().map_err(|e| e.to_string())?;
    let req = ToolCallRequest { name, arguments };
    let resp = client.call_tool(&req).await.map_err(|e| e.to_string())?;
    serde_json::to_value(&resp).map_err(|e| e.to_string())
}

#[tauri::command]
pub fn set_server_url(mcp: State<'_, SharedMcp>, url: String) -> Result<(), String> {
    let mut client = mcp.lock().map_err(|e| e.to_string())?;
    client.set_url(&url);
    Ok(())
}

#[tauri::command]
pub fn get_state(state: State<'_, SharedState>) -> Result<Value, String> {
    let s = state.lock().map_err(|e| e.to_string())?;
    serde_json::to_value(&*s).map_err(|e| e.to_string())
}
