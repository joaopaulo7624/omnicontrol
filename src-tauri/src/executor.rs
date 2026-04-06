use crate::core::{ActionStep, ActionType, CoreError, Result, ScrollDirection};
use enigo::{Enigo, Key, Keyboard, Mouse, Settings};
use screenshot::Screen;
use std::time::Duration;
use tokio::time::sleep;
use tracing::{debug, error, info};

pub struct InputExecutor {
    enigo: Enigo,
}

impl InputExecutor {
    pub fn new() -> Self {
        let enigo = Enigo::new(&Settings::default()).unwrap();
        Self { enigo }
    }

    /// Validate coordinates against screen bounds
    fn validate_coordinates(&self, x: i32, y: i32) -> Result<(i32, i32)> {
        let screen = Screen::all().map_err(|e| {
            CoreError::ScreenCapture(format!("Failed to get screen info: {}", e))
        })?;

        if screen.is_empty() {
            return Err(CoreError::InvalidCoordinates(x, y, 0, 0));
        }

        let primary = &screen[0];
        let width = primary.width as i32;
        let height = primary.height as i32;

        // Allow 10px margin from edges for safety
        let margin = 10;
        
        if x < margin || x > width - margin || y < margin || y > height - margin {
            return Err(CoreError::InvalidCoordinates(x, y, width as u32, height as u32));
        }

        Ok((x, y))
    }

    /// Execute a single action step
    pub async fn execute(&mut self, step: &ActionStep) -> Result<String> {
        info!("Executing action: {:?}", step.action);

        match &step.action {
            ActionType::Click { x, y } => self.click(*x, *y).await,
            ActionType::DoubleClick { x, y } => self.double_click(*x, *y).await,
            ActionType::RightClick { x, y } => self.right_click(*x, *y).await,
            ActionType::Type { text } => self.type_text(text).await,
            ActionType::PressKey { key } => self.press_key(key).await,
            ActionType::Scroll { x, y, direction } => {
                self.scroll(*x, *y, direction.clone()).await
            }
            ActionType::Wait { milliseconds } => self.wait(*milliseconds).await,
            ActionType::Screenshot => self.take_screenshot(),
            ActionType::MoveMouse { x, y } => self.move_mouse(*x, *y).await,
        }
    }

    async fn click(&mut self, x: i32, y: i32) -> Result<String> {
        let (validated_x, validated_y) = self.validate_coordinates(x, y)?;
        
        debug!("Moving mouse to ({}, {})", validated_x, validated_y);
        self.enigo
            .move_mouse(validated_x, validated_y, enigo::Coordinate::Abs)
            .map_err(|e| CoreError::InputSimulation(e.to_string()))?;

        sleep(Duration::from_millis(50)).await;

        debug!("Performing left click");
        self.enigo
            .button(enigo::Button::Left, enigo::Direction::Click)
            .map_err(|e| CoreError::InputSimulation(e.to_string()))?;

        Ok(format!("Clicked at ({}, {})", validated_x, validated_y))
    }

    async fn double_click(&mut self, x: i32, y: i32) -> Result<String> {
        let (validated_x, validated_y) = self.validate_coordinates(x, y)?;
        
        self.enigo
            .move_mouse(validated_x, validated_y, enigo::Coordinate::Abs)
            .map_err(|e| CoreError::InputSimulation(e.to_string()))?;

        sleep(Duration::from_millis(50)).await;

        self.enigo
            .button(enigo::Button::Left, enigo::Direction::Click)
            .map_err(|e| CoreError::InputSimulation(e.to_string()))?;
        
        sleep(Duration::from_millis(100)).await;
        
        self.enigo
            .button(enigo::Button::Left, enigo::Direction::Click)
            .map_err(|e| CoreError::InputSimulation(e.to_string()))?;

        Ok(format!("Double clicked at ({}, {})", validated_x, validated_y))
    }

    async fn right_click(&mut self, x: i32, y: i32) -> Result<String> {
        let (validated_x, validated_y) = self.validate_coordinates(x, y)?;
        
        self.enigo
            .move_mouse(validated_x, validated_y, enigo::Coordinate::Abs)
            .map_err(|e| CoreError::InputSimulation(e.to_string()))?;

        sleep(Duration::from_millis(50)).await;

        self.enigo
            .button(enigo::Button::Right, enigo::Direction::Click)
            .map_err(|e| CoreError::InputSimulation(e.to_string()))?;

        Ok(format!("Right clicked at ({}, {})", validated_x, validated_y))
    }

    async fn type_text(&mut self, text: &str) -> Result<String> {
        debug!("Typing text: {}", text);
        
        // Type character by character for better compatibility
        for ch in text.chars() {
            self.enigo
                .key(enigo::Key::Unicode(ch), enigo::Direction::Click)
                .map_err(|e| CoreError::InputSimulation(e.to_string()))?;
            sleep(Duration::from_millis(10)).await;
        }

        Ok(format!("Typed: {}", text))
    }

    async fn press_key(&mut self, key: &str) -> Result<String> {
        debug!("Pressing key: {}", key);
        
        let key_enum = match key.to_lowercase().as_str() {
            "enter" | "return" => Key::Return,
            "tab" => Key::Tab,
            "space" => Key::Space,
            "backspace" => Key::Backspace,
            "delete" => Key::Delete,
            "escape" | "esc" => Key::Escape,
            "up" => Key::UpArrow,
            "down" => Key::DownArrow,
            "left" => Key::LeftArrow,
            "right" => Key::RightArrow,
            "home" => Key::Home,
            "end" => Key::End,
            "pageup" => Key::PageUp,
            "pagedown" => Key::PageDown,
            "f1" => Key::F1,
            "f2" => Key::F2,
            "f3" => Key::F3,
            "f4" => Key::F4,
            "f5" => Key::F5,
            "f6" => Key::F6,
            "f7" => Key::F7,
            "f8" => Key::F8,
            "f9" => Key::F9,
            "f10" => Key::F10,
            "f11" => Key::F11,
            "f12" => Key::F12,
            "ctrl" => Key::Control,
            "alt" => Key::Alt,
            "shift" => Key::Shift,
            "meta" | "win" | "command" => Key::Meta,
            other => Key::Unicode(other.chars().next().unwrap_or(' ')),
        };

        self.enigo
            .key(key_enum, enigo::Direction::Click)
            .map_err(|e| CoreError::InputSimulation(e.to_string()))?;

        Ok(format!("Pressed key: {}", key))
    }

    async fn scroll(&mut self, x: i32, y: i32, direction: ScrollDirection) -> Result<String> {
        let (validated_x, validated_y) = self.validate_coordinates(x, y)?;
        
        self.enigo
            .move_mouse(validated_x, validated_y, enigo::Coordinate::Abs)
            .map_err(|e| CoreError::InputSimulation(e.to_string()))?;

        let amount = match direction {
            ScrollDirection::Up => 1,
            ScrollDirection::Down => -1,
            ScrollDirection::Left => 1,
            ScrollDirection::Right => -1,
        };

        match direction {
            ScrollDirection::Up | ScrollDirection::Down => {
                self.enigo
                    .scroll(amount, enigo::Axis::Vertical)
                    .map_err(|e| CoreError::InputSimulation(e.to_string()))?;
            }
            ScrollDirection::Left | ScrollDirection::Right => {
                self.enigo
                    .scroll(amount, enigo::Axis::Horizontal)
                    .map_err(|e| CoreError::InputSimulation(e.to_string()))?;
            }
        }

        Ok(format!("Scrolled {:?} at ({}, {})", direction, validated_x, validated_y))
    }

    async fn wait(&self, milliseconds: u64) -> Result<String> {
        debug!("Waiting for {}ms", milliseconds);
        sleep(Duration::from_millis(milliseconds)).await;
        Ok(format!("Waited for {}ms", milliseconds))
    }

    fn take_screenshot(&self) -> Result<String> {
        debug!("Taking screenshot");
        // This is handled by the screen capture module
        Ok("Screenshot captured".to_string())
    }

    async fn move_mouse(&mut self, x: i32, y: i32) -> Result<String> {
        let (validated_x, validated_y) = self.validate_coordinates(x, y)?;
        
        debug!("Moving mouse to ({}, {})", validated_x, validated_y);
        self.enigo
            .move_mouse(validated_x, validated_y, enigo::Coordinate::Abs)
            .map_err(|e| CoreError::InputSimulation(e.to_string()))?;

        Ok(format!("Moved mouse to ({}, {})", validated_x, validated_y))
    }
}

impl Default for InputExecutor {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_executor_creation() {
        let executor = InputExecutor::new();
        assert!(true); // Basic creation test
    }
}
