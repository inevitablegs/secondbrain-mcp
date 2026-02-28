/// SecondBrain Tauri library — wires up plugins, state, and commands.

mod mcp;
mod state;
mod storage;

use mcp::client::McpClient;
use mcp::commands::SharedMcp;
use state::{AppState, SharedState};
use std::sync::Mutex;

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let app_state: SharedState = Mutex::new(AppState::default());
    let mcp_client: SharedMcp = Mutex::new(McpClient::new(&AppState::default().server_url));

    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_fs::init())
        .plugin(tauri_plugin_dialog::init())
        .manage(app_state)
        .manage(mcp_client)
        .invoke_handler(tauri::generate_handler![
            mcp::commands::check_health,
            mcp::commands::list_tools,
            mcp::commands::call_tool,
            mcp::commands::set_server_url,
            mcp::commands::get_state,
        ])
        .run(tauri::generate_context!())
        .expect("error while running SecondBrain");
}
