use serde::{Deserialize, Serialize};
use thiserror::Error;
use uuid::Uuid;

/// Action types supported by the agent
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "action_type", content = "parameters")]
pub enum ActionType {
    Click { x: i32, y: i32 },
    DoubleClick { x: i32, y: i32 },
    RightClick { x: i32, y: i32 },
    Type { text: String },
    PressKey { key: String },
    Scroll { x: i32, y: i32, direction: ScrollDirection },
    Wait { milliseconds: u64 },
    Screenshot,
    MoveMouse { x: i32, y: i32 },
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub enum ScrollDirection {
    Up,
    Down,
    Left,
    Right,
}

/// Security classification for actions
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub enum SecurityLevel {
    Safe,
    Caution,
    Dangerous,
    Blocked,
}

/// Result of security analysis
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SecurityAnalysis {
    pub level: SecurityLevel,
    pub category: Option<String>,
    pub reason: String,
    pub requires_confirmation: bool,
}

/// Core error types
#[derive(Error, Debug)]
pub enum CoreError {
    #[error("Screen capture failed: {0}")]
    ScreenCapture(String),
    
    #[error("Input simulation failed: {0}")]
    InputSimulation(String),
    
    #[error("HTTP request failed: {0}")]
    HttpRequest(#[from] reqwest::Error),
    
    #[error("JSON parsing failed: {0}")]
    JsonParse(#[from] serde_json::Error),
    
    #[error("Security violation: {0}")]
    SecurityViolation(String),
    
    #[error("Invalid coordinates: x={0}, y={1}, screen_size={2}x{3}")]
    InvalidCoordinates(i32, i32, u32, u32),
    
    #[error("LLM API error: {0}")]
    LlmApi(String),
    
    #[error("Configuration error: {0}")]
    Configuration(String),
}

pub type Result<T> = std::result::Result<T, CoreError>;

/// Session state
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SessionState {
    pub id: Uuid,
    pub user_input: String,
    pub current_plan: Vec<ActionStep>,
    pub current_step_index: usize,
    pub screenshot_path: Option<String>,
    pub status: SessionStatus,
    pub created_at: chrono::DateTime<chrono::Utc>,
    pub updated_at: chrono::DateTime<chrono::Utc>,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub enum SessionStatus {
    Pending,
    Planning,
    WaitingConfirmation,
    Executing,
    Completed,
    Failed,
    Cancelled,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ActionStep {
    pub id: Uuid,
    pub action: ActionType,
    pub description: String,
    pub security_analysis: Option<SecurityAnalysis>,
    pub confirmed: bool,
    pub executed: bool,
    pub result: Option<String>,
}

/// Configuration for the agent
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AgentConfig {
    pub llm_provider: String,
    pub api_key: String,
    pub model: String,
    pub require_confirmation: bool,
    pub max_steps: usize,
    pub timeout_seconds: u64,
    pub vision_enabled: bool,
    pub debug_mode: bool,
}

impl Default for AgentConfig {
    fn default() -> Self {
        Self {
            llm_provider: "openai".to_string(),
            api_key: String::new(),
            model: "gpt-4o".to_string(),
            require_confirmation: true,
            max_steps: 50,
            timeout_seconds: 300,
            vision_enabled: true,
            debug_mode: false,
        }
    }
}
