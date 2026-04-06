#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use serde::Serialize;

#[derive(Debug, Clone, Default)]
pub struct AppState {
    pub is_running: bool,
    pub current_task: Option<String>,
}

#[derive(Serialize)]
pub struct CommandResponse {
    pub success: bool,
    pub message: String,
}

#[derive(Serialize)]
pub struct SystemInfo {
    pub os: String,
    pub python_available: bool,
}

#[tauri::command]
async fn ping() -> Result<String, String> {
    Ok("pong".to_string())
}

#[tauri::command]
async fn send_command(input: String) -> Result<CommandResponse, String> {
    log::info!("Command: {}", input);
    Ok(CommandResponse {
        success: true,
        message: format!("Received: {}", input),
    })
}

#[tauri::command]
async fn stop() -> Result<String, String> {
    Ok("stopped".to_string())
}

#[tauri::command]
async fn get_system_info() -> Result<SystemInfo, String> {
    let os = std::env::consts::OS.to_string();
    let python_available = std::process::Command::new("python3")
        .arg("--version")
        .output()
        .is_ok();
    Ok(SystemInfo { os, python_available })
}

#[tauri::command]
async fn get_config() -> Result<serde_json::Value, String> {
    Ok(serde_json::json!({
        "vision": {"provider": "ollama", "model": "llava"},
        "agent": {"max_steps": 20, "require_confirmation": true}
    }))
}

fn main() {
    env_logger::init();
    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .invoke_handler(tauri::generate_handler![
            ping,
            send_command,
            stop,
            get_system_info,
            get_config,
        ])
        .run(tauri::generate_context!())
        .expect("Failed to run OmniControl");
}
