// Prevent the default window from showing up
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod core;
mod security;
mod executor;

use core::{
    ActionStep, ActionType, AgentConfig, Result, ScrollDirection, SecurityAnalysis,
    SecurityLevel, SessionState, SessionStatus,
};
use security::SecurityGuard;
use executor::InputExecutor;

use serde::{Deserialize, Serialize};
use std::sync::Arc;
use tauri::{Manager, State};
use tokio::sync::{mpsc, Mutex, RwLock};
use tracing::{error, info};
use uuid::Uuid;

/// Shared application state
struct AppState {
    config: RwLock<AgentConfig>,
    security_guard: SecurityGuard,
    sessions: RwLock<Vec<SessionState>>,
}

impl AppState {
    fn new() -> Self {
        Self {
            config: RwLock::new(AgentConfig::default()),
            security_guard: SecurityGuard::new(),
            sessions: RwLock::new(Vec::new()),
        }
    }
}

#[derive(Debug, Serialize, Deserialize)]
struct ExecuteCommandRequest {
    user_input: String,
}

#[derive(Debug, Serialize, Deserialize)]
struct ExecuteCommandResponse {
    session_id: Uuid,
    status: String,
    message: String,
}

#[derive(Debug, Serialize, Deserialize)]
struct ConfirmActionRequest {
    session_id: Uuid,
    step_id: Uuid,
    confirmed: bool,
}

#[derive(Debug, Serialize, Deserialize)]
struct SessionInfo {
    id: Uuid,
    status: SessionStatus,
    user_input: String,
    current_step: usize,
    total_steps: usize,
}

#[tauri::command]
async fn initialize_session(
    state: State<'_, Arc<AppState>>,
    user_input: String,
) -> Result<ExecuteCommandResponse, String> {
    let session_id = Uuid::new_v4();
    
    let mut sessions = state.sessions.write().await;
    let session = SessionState {
        id: session_id,
        user_input: user_input.clone(),
        current_plan: vec![],
        current_step_index: 0,
        screenshot_path: None,
        status: SessionStatus::Pending,
        created_at: chrono::Utc::now(),
        updated_at: chrono::Utc::now(),
    };
    
    sessions.push(session);
    
    info!("Initialized session {} for input: {}", session_id, user_input);
    
    Ok(ExecuteCommandResponse {
        session_id,
        status: "pending".to_string(),
        message: "Session initialized, waiting for planning".to_string(),
    })
}

#[tauri::command]
async fn get_session_info(
    state: State<'_, Arc<AppState>>,
    session_id: Uuid,
) -> Result<SessionInfo, String> {
    let sessions = state.sessions.read().await;
    
    let session = sessions
        .iter()
        .find(|s| s.id == session_id)
        .ok_or_else(|| format!("Session {} not found", session_id))?;
    
    Ok(SessionInfo {
        id: session.id,
        status: session.status.clone(),
        user_input: session.user_input.clone(),
        current_step: session.current_step_index,
        total_steps: session.current_plan.len(),
    })
}

#[tauri::command]
async fn confirm_action(
    state: State<'_, Arc<AppState>>,
    request: ConfirmActionRequest,
) -> Result<String, String> {
    let mut sessions = state.sessions.write().await;
    
    let session = sessions
        .iter_mut()
        .find(|s| s.id == request.session_id)
        .ok_or_else(|| format!("Session {} not found", request.session_id))?;
    
    let step = session
        .current_plan
        .iter_mut()
        .find(|s| s.id == request.step_id)
        .ok_or_else(|| format!("Step {} not found", request.step_id))?;
    
    step.confirmed = request.confirmed;
    
    if !request.confirmed {
        session.status = SessionStatus::Cancelled;
        return Ok("Action rejected by user".to_string());
    }
    
    Ok("Action confirmed".to_string())
}

#[tauri::command]
async fn get_security_stats() -> Result<serde_json::Value, String> {
    let guard = SecurityGuard::new();
    let stats = guard.get_stats();
    
    Ok(serde_json::json!({
        "total_patterns": stats.total_patterns,
        "total_injection_patterns": stats.total_injection_patterns,
        "total_dangerous_commands": stats.total_dangerous_commands,
        "categories": stats.categories,
    }))
}

#[tauri::command]
async fn analyze_command_security(
    state: State<'_, Arc<AppState>>,
    command: String,
) -> Result<SecurityAnalysis, String> {
    let analysis = state.security_guard.analyze_command(&command);
    Ok(analysis)
}

#[tauri::command]
async fn update_config(
    state: State<'_, Arc<AppState>>,
    config: AgentConfig,
) -> Result<String, String> {
    let mut current_config = state.config.write().await;
    *current_config = config;
    Ok("Configuration updated successfully".to_string())
}

#[tauri::command]
async fn get_config(state: State<'_, Arc<AppState>>) -> Result<AgentConfig, String> {
    let config = state.config.read().await;
    Ok(config.clone())
}

fn main() {
    // Initialize logging
    tracing_subscriber::fmt()
        .with_env_filter(
            tracing_subscriber::EnvFilter::from_default_env()
                .add_directive("omnicontrol=debug".parse().unwrap()),
        )
        .init();

    info!("Starting OmniControl v2.0.0");

    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_fs::init())
        .plugin(tauri_plugin_dialog::init())
        .manage(Arc::new(AppState::new()))
        .invoke_handler(tauri::generate_handler![
            initialize_session,
            get_session_info,
            confirm_action,
            get_security_stats,
            analyze_command_security,
            update_config,
            get_config,
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
