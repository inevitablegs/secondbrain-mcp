/// MCP client — HTTP requests to the MCP-compatible backend.

use reqwest::Client;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::time::Duration;

#[derive(Debug, Serialize)]
pub struct ToolCallRequest {
    pub name: String,
    pub arguments: Value,
}

#[derive(Debug, Deserialize)]
pub struct ToolCallResponse {
    pub content: Vec<ContentBlock>,
    #[serde(default)]
    pub is_error: bool,
}

#[derive(Debug, Deserialize)]
pub struct ContentBlock {
    #[serde(rename = "type")]
    pub kind: String,
    pub text: Option<String>,
}

#[derive(Debug, Deserialize)]
pub struct ToolInfo {
    pub name: String,
    pub description: Option<String>,
}

pub struct McpClient {
    http: Client,
    base_url: String,
}

impl McpClient {
    pub fn new(base_url: &str) -> Self {
        let http = Client::builder()
            .timeout(Duration::from_secs(30))
            .build()
            .expect("failed to build HTTP client");
        Self {
            http,
            base_url: base_url.trim_end_matches('/').to_string(),
        }
    }

    pub fn set_url(&mut self, url: &str) {
        self.base_url = url.trim_end_matches('/').to_string();
    }

    pub async fn health(&self) -> Result<bool, reqwest::Error> {
        let resp = self
            .http
            .get(format!("{}/health", self.base_url))
            .send()
            .await?;
        Ok(resp.status().is_success())
    }

    pub async fn list_tools(&self) -> Result<Vec<ToolInfo>, reqwest::Error> {
        let resp = self
            .http
            .get(format!("{}/mcp/tools", self.base_url))
            .send()
            .await?
            .json::<Vec<ToolInfo>>()
            .await?;
        Ok(resp)
    }

    pub async fn call_tool(&self, req: &ToolCallRequest) -> Result<ToolCallResponse, reqwest::Error> {
        let resp = self
            .http
            .post(format!("{}/mcp/call", self.base_url))
            .json(req)
            .send()
            .await?
            .json::<ToolCallResponse>()
            .await?;
        Ok(resp)
    }
}
