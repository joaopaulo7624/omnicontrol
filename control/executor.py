"""Action executor - Executes planned actions with safety checks.

Routes action commands to appropriate controllers (mouse, keyboard, etc.)
with security guardrail enforcement.
"""

from __future__ import annotations

import asyncio
import time
from typing import Any, Optional
from loguru import logger

from config.settings import config
from core.security import security_guard, ActionRequest, ActionSeverity, ActionCategory
from core.state import app_state, ActionLog
from core.screen_capture import screen_capture
from control.gui import mouse, keyboard, uia, wait, get_screen_size


class ActionExecutor:
    """Executes actions with security checks and logging."""
    
    def __init__(self):
        self._log = logger.bind(component="executor")
    
    async def execute(self, action_dict: dict) -> dict:
        """Execute an action from the planner.
        
        Args:
            action_dict: Dict with 'action', 'description', 'parameters', etc.
            
        Returns:
            Result dict with success status and output
        """
        action_type = action_dict.get("action", "unknown")
        description = action_dict.get("description", "")
        parameters = action_dict.get("parameters", {})
        is_destructive = action_dict.get("is_destructive", False)
        
        # Create action request for security check
        action_request = ActionRequest(
            action_type=action_type,
            description=description,
            parameters=parameters,
            reasoning=action_dict.get("reasoning", ""),
        )
        
        # Auto-mark as destructive if flagged
        if is_destructive:
            action_request.severity = ActionSeverity.DESTRUCTIVE
        
        # Classify and get approval
        action_request = security_guard.classify_action(action_request)
        approved = await security_guard.approve_action(action_request)
        
        if not approved:
            return {
                "success": False,
                "error": "Action blocked by security guardrail",
                "action": action_type,
            }
        
        # Capture screenshot before action (for logging)
        screenshot_before = None
        try:
            img = screen_capture.capture_full()
            screenshot_before = screen_capture.save_screenshot(img, prefix="before")
            app_state.set_last_screenshot(str(screenshot_before))
        except Exception as e:
            self._log.warning(f"Failed to capture before screenshot: {e}")
        
        # Execute the action
        start_time = time.time()
        try:
            result = await self._dispatch_action(action_type, parameters)
            duration_ms = int((time.time() - start_time) * 1000)
            
            # Capture screenshot after action
            screenshot_after = None
            try:
                img = screen_capture.capture_full()
                screenshot_after = screen_capture.save_screenshot(img, prefix="after")
            except Exception as e:
                self._log.warning(f"Failed to capture after screenshot: {e}")
            
            # Log the action
            action_log = ActionLog(
                action_type=action_type,
                description=description,
                parameters=parameters,
                success=result.get("success", True),
                error=result.get("error"),
                screenshot_before=str(screenshot_before) if screenshot_before else None,
                screenshot_after=str(screenshot_after) if screenshot_after else None,
                duration_ms=duration_ms,
            )
            app_state.log_action(action_log)
            
            return result
            
        except Exception as e:
            duration_ms = int((time.time() - start_time) * 1000)
            error_msg = str(e)
            self._log.error(f"Action execution failed: {action_type} | {error_msg}")
            
            action_log = ActionLog(
                action_type=action_type,
                description=description,
                parameters=parameters,
                success=False,
                error=error_msg,
                duration_ms=duration_ms,
            )
            app_state.log_action(action_log)
            
            return {
                "success": False,
                "error": error_msg,
                "action": action_type,
            }
    
    async def _dispatch_action(self, action_type: str, params: dict) -> dict:
        """Dispatch to the appropriate controller method."""
        
        actions = {
            "click": self._action_click,
            "double_click": self._action_double_click,
            "right_click": self._action_right_click,
            "type_text": self._action_type_text,
            "paste_text": self._action_paste_text,
            "hotkey": self._action_hotkey,
            "press_key": self._action_press_key,
            "scroll": self._action_scroll,
            "drag": self._action_drag,
            "move_mouse": self._action_move_mouse,
            "wait": self._action_wait,
            "screenshot": self._action_screenshot,
            "copy": self._action_copy,
            "select_all": self._action_select_all,
            "open_app": self._action_open_app,
            "done": self._action_done,
        }
        
        handler = actions.get(action_type)
        if handler:
            return await handler(params)
        else:
            self._log.warning(f"Unknown action type: {action_type}")
            return {
                "success": False,
                "error": f"Unknown action type: {action_type}",
            }
    
    async def _action_click(self, params: dict) -> dict:
        """Execute a click action with coordinate validation.
        
        Validates coordinates are within screen bounds before clicking.
        
        Args:
            params: Action parameters with x, y, button
            
        Returns:
            Result dict with success status
        """
        x = params.get("x")
        y = params.get("y")
        button = params.get("button", "left")
        
        if x is not None and y is not None:
            # Normalize coordinates if they're relative (0-1 range)
            if 0 <= x <= 1 and 0 <= y <= 1:
                screen_w, screen_h = get_screen_size()
                x = int(x * screen_w)
                y = int(y * screen_h)
            
            # Validate coordinates are within screen bounds
            screen_w, screen_h = get_screen_size()
            if not self._validate_coordinates(x, y, screen_w, screen_h):
                error_msg = f"Coordinates ({x}, {y}) out of bounds (screen: {screen_w}x{screen_h})"
                self._log.error(error_msg)
                return {"success": False, "error": error_msg}
            
            mouse.click(x=x, y=y, button=button)
        else:
            mouse.click(button=button)
        
        return {"success": True, "action": "click", "position": (x, y)}
    
    def _validate_coordinates(self, x: int, y: int, screen_w: int, screen_h: int) -> bool:
        """Validate that coordinates are within screen bounds.
        
        Args:
            x: X coordinate
            y: Y coordinate
            screen_w: Screen width
            screen_h: Screen height
            
        Returns:
            True if valid, False otherwise
        """
        # Add margin for safety (avoid extreme edges)
        margin = 10
        return (margin <= x < screen_w - margin and 
                margin <= y < screen_h - margin)
    
    async def _action_double_click(self, params: dict) -> dict:
        x = params.get("x")
        y = params.get("y")
        mouse.double_click(x=x, y=y)
        return {"success": True, "action": "double_click"}
    
    async def _action_right_click(self, params: dict) -> dict:
        x = params.get("x")
        y = params.get("y")
        mouse.right_click(x=x, y=y)
        return {"success": True, "action": "right_click"}
    
    async def _action_type_text(self, params: dict) -> dict:
        text = params.get("text", "")
        if not text:
            return {"success": False, "error": "No text to type"}
        keyboard.type_text(text)
        return {"success": True, "action": "type_text", "text_length": len(text)}
    
    async def _action_paste_text(self, params: dict) -> dict:
        text = params.get("text", "")
        if not text:
            return {"success": False, "error": "No text to paste"}
        keyboard.paste_text(text)
        return {"success": True, "action": "paste_text", "text_length": len(text)}
    
    async def _action_hotkey(self, params: dict) -> dict:
        keys = params.get("keys", [])
        if not keys:
            return {"success": False, "error": "No keys specified"}
        keyboard.hotkey(*keys)
        return {"success": True, "action": "hotkey", "keys": keys}
    
    async def _action_press_key(self, params: dict) -> dict:
        key = params.get("key", "")
        if not key:
            return {"success": False, "error": "No key specified"}
        presses = params.get("presses", 1)
        keyboard.press_key(key, presses=presses)
        return {"success": True, "action": "press_key", "key": key}
    
    async def _action_scroll(self, params: dict) -> dict:
        direction = params.get("direction", "down")
        amount = params.get("amount", 3)
        
        if direction == "up":
            amount = abs(amount)
        elif direction == "down":
            amount = -abs(amount)
        elif direction == "left":
            mouse.hscroll(-abs(amount))
            return {"success": True, "action": "scroll", "direction": "left"}
        elif direction == "right":
            mouse.hscroll(abs(amount))
            return {"success": True, "action": "scroll", "direction": "right"}
        
        mouse.scroll(amount)
        return {"success": True, "action": "scroll", "direction": direction, "amount": amount}
    
    async def _action_drag(self, params: dict) -> dict:
        x = params.get("x", 0)
        y = params.get("y", 0)
        duration = params.get("duration", 0.5)
        mouse.drag_to(x, y, duration=duration)
        return {"success": True, "action": "drag", "to": (x, y)}
    
    async def _action_move_mouse(self, params: dict) -> dict:
        x = params.get("x", 0)
        y = params.get("y", 0)
        duration = params.get("duration", 0.3)
        mouse.move_to(x, y, duration=duration)
        return {"success": True, "action": "move_mouse", "position": (x, y)}
    
    async def _action_wait(self, params: dict) -> dict:
        duration = params.get("duration", 1.0)
        wait(duration)
        return {"success": True, "action": "wait", "duration": duration}
    
    async def _action_screenshot(self, params: dict) -> dict:
        img = screen_capture.capture_full()
        path = screen_capture.save_screenshot(img)
        app_state.set_last_screenshot(str(path))
        return {
            "success": True,
            "action": "screenshot",
            "path": str(path),
            "size": img.size,
        }
    
    async def _action_copy(self, params: dict) -> dict:
        if uia.is_available:
            # Try UIAutomation copy first
            pass
        keyboard.hotkey("ctrl", "c")
        wait(0.2)
        return {"success": True, "action": "copy"}
    
    async def _action_select_all(self, params: dict) -> dict:
        keyboard.hotkey("ctrl", "a")
        wait(0.2)
        return {"success": True, "action": "select_all"}
    
    async def _action_open_app(self, params: dict) -> dict:
        """Open an application."""
        app_name = params.get("app", "")
        if not app_name:
            return {"success": False, "error": "No app specified"}
        
        import platform
        import subprocess
        
        system = platform.system()
        
        try:
            if system == "Windows":
                os.system(f'start {app_name}')
            elif system == "Darwin":
                subprocess.Popen(["open", "-a", app_name])
            elif system == "Linux":
                subprocess.Popen([app_name])
            
            wait(1.0)  # Wait for app to launch
            return {"success": True, "action": "open_app", "app": app_name}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _action_done(self, params: dict) -> dict:
        """Mark task as complete."""
        result = params.get("result", "Task completed")
        app_state.state = "idle"
        return {"success": True, "action": "done", "result": result}


# Global executor instance
action_executor = ActionExecutor()
