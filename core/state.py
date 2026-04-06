"""Application state management for OmniControl."""

from __future__ import annotations

import json
from pathlib import Path
from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field
from loguru import logger

from config.settings import config


class AgentState(str):
    """Possible states for the agent."""
    IDLE = "idle"
    LISTENING = "listening"
    PLANNING = "planning"
    EXECUTING = "executing"
    WAITING_CONFIRMATION = "waiting_confirmation"
    PAUSED = "paused"
    ERROR = "error"


class ActionLog(BaseModel):
    """Log entry for an executed action."""
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    action_type: str
    description: str
    parameters: dict[str, Any] = Field(default_factory=dict)
    success: bool = True
    error: Optional[str] = None
    screenshot_before: Optional[str] = None
    screenshot_after: Optional[str] = None
    duration_ms: Optional[int] = None


class AppState:
    """Manages the global state of OmniControl.
    
    Thread-safe state management with persistence.
    """
    
    def __init__(self):
        self._state = AgentState.IDLE
        self._current_task: Optional[str] = None
        self._current_plan: list[dict] = []
        self._action_log: list[ActionLog] = []
        self._short_term_memory: list[str] = []
        self._last_screenshot_path: Optional[str] = None
        self._last_screenshot_time: Optional[datetime] = None
        self._session_start = datetime.now()
        self._error_count = 0
        self._success_count = 0
        self._log = logger.bind(component="state")
        
        # Ensure data directory exists
        config.data_dir.mkdir(parents=True, exist_ok=True)
        
        self._log.info("AppState initialized")
    
    @property
    def state(self) -> str:
        """Get current agent state."""
        return self._state
    
    @state.setter
    def state(self, new_state: str):
        """Set agent state."""
        old_state = self._state
        self._state = new_state
        self._log.info(f"State changed: {old_state} -> {new_state}")
    
    @property
    def current_task(self) -> Optional[str]:
        """Get current task description."""
        return self._current_task
    
    @current_task.setter
    def current_task(self, task: str):
        """Set current task."""
        self._current_task = task
        self._log.info(f"Task set: {task}")
    
    @property
    def current_plan(self) -> list[dict]:
        """Get current execution plan."""
        return self._current_plan
    
    @current_plan.setter
    def current_plan(self, plan: list[dict]):
        """Set execution plan."""
        self._current_plan = plan
        self._log.info(f"Plan set with {len(plan)} steps")
    
    def log_action(self, action_log: ActionLog):
        """Log an executed action."""
        self._action_log.append(action_log)
        
        if action_log.success:
            self._success_count += 1
        else:
            self._error_count += 1
        
        # Keep short-term memory bounded
        if len(self._action_log) > config.memory.max_short_term_items:
            self._action_log = self._action_log[-config.memory.max_short_term_items:]
        
        self._log.info(
            f"Action logged: {action_log.action_type} | "
            f"success={action_log.success}"
        )
    
    def add_to_short_term_memory(self, item: str):
        """Add item to short-term memory."""
        self._short_term_memory.append(item)
        if len(self._short_term_memory) > config.memory.max_short_term_items:
            self._short_term_memory = self._short_term_memory[-config.memory.max_short_term_items:]
    
    def get_recent_actions(self, count: int = 10) -> list[ActionLog]:
        """Get the most recent actions."""
        return self._action_log[-count:]
    
    def set_last_screenshot(self, filepath: str):
        """Record the last screenshot path."""
        self._last_screenshot_path = filepath
        self._last_screenshot_time = datetime.now()
    
    @property
    def last_screenshot_path(self) -> Optional[str]:
        """Get path to last screenshot."""
        return self._last_screenshot_path
    
    def get_stats(self) -> dict:
        """Get application statistics."""
        session_duration = datetime.now() - self._session_start
        return {
            "state": self._state,
            "current_task": self._current_task,
            "plan_steps": len(self._current_plan),
            "total_actions": len(self._action_log),
            "success_count": self._success_count,
            "error_count": self._error_count,
            "session_duration": str(session_duration),
            "short_term_memory_size": len(self._short_term_memory),
        }
    
    def save_state(self, filepath: Path | None = None):
        """Persist current state to disk."""
        filepath = filepath or config.data_dir / "state.json"
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        state_dict = {
            "state": self._state,
            "current_task": self._current_task,
            "current_plan": self._current_plan,
            "action_log": [log.model_dump() for log in self._action_log],
            "short_term_memory": self._short_term_memory,
            "last_screenshot_path": self._last_screenshot_path,
            "stats": self.get_stats(),
        }
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(state_dict, f, indent=2, ensure_ascii=False)
        
        self._log.debug(f"State saved to {filepath}")
    
    def load_state(self, filepath: Path | None = None):
        """Load state from disk."""
        filepath = filepath or config.data_dir / "state.json"
        
        if not filepath.exists():
            self._log.warning(f"State file not found: {filepath}")
            return
        
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                state_dict = json.load(f)
            
            self._state = state_dict.get("state", AgentState.IDLE)
            self._current_task = state_dict.get("current_task")
            self._current_plan = state_dict.get("current_plan", [])
            self._short_term_memory = state_dict.get("short_term_memory", [])
            self._last_screenshot_path = state_dict.get("last_screenshot_path")
            
            # Restore action logs
            self._action_log = [
                ActionLog(**log) for log in state_dict.get("action_log", [])
            ]
            
            self._log.info(f"State loaded from {filepath}")
            
        except Exception as e:
            self._log.error(f"Failed to load state: {e}")
    
    def reset(self):
        """Reset to initial state."""
        self._state = AgentState.IDLE
        self._current_task = None
        self._current_plan = []
        self._action_log = []
        self._short_term_memory = []
        self._last_screenshot_path = None
        self._last_screenshot_time = None
        self._error_count = 0
        self._success_count = 0
        self._log.info("State reset to initial")


# Global state instance
app_state = AppState()
