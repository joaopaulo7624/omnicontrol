"""Global hotkey manager for OmniControl.

Registers system-wide hotkeys for:
- Toggle agent activation
- Emergency stop
- Screen capture
- Voice input
"""

from __future__ import annotations

import threading
import platform
from typing import Callable, Optional
from loguru import logger

from config.settings import config


class HotkeyManager:
    """Manages global keyboard shortcuts.
    
    Uses the 'keyboard' library for cross-platform hotkey registration.
    Note: Requires elevated privileges on some systems.
    """
    
    def __init__(self):
        self._log = logger.bind(component="hotkeys")
        self._registered = False
        self._callbacks: dict[str, Callable] = {}
    
    def register_all(self):
        """Register all configured hotkeys."""
        if self._registered:
            return
        
        try:
            import keyboard
            
            # Toggle agent
            keyboard.add_hotkey(
                config.hotkeys.toggle_agent,
                self._on_toggle_agent,
                suppress=False,
            )
            self._log.info(f"Hotkey registered: {config.hotkeys.toggle_agent} -> toggle")
            
            # Emergency stop
            keyboard.add_hotkey(
                config.hotkeys.emergency_stop,
                self._on_emergency_stop,
                suppress=False,
            )
            self._log.info(f"Hotkey registered: {config.hotkeys.emergency_stop} -> stop")
            
            # Capture screen
            keyboard.add_hotkey(
                config.hotkeys.capture_screen,
                self._on_capture_screen,
                suppress=False,
            )
            self._log.info(f"Hotkey registered: {config.hotkeys.capture_screen} -> screenshot")
            
            # Voice input
            keyboard.add_hotkey(
                config.hotkeys.voice_input,
                self._on_voice_input,
                suppress=False,
            )
            self._log.info(f"Hotkey registered: {config.hotkeys.voice_input} -> voice")
            
            self._registered = True
            self._log.info("All hotkeys registered")
            
        except ImportError:
            self._log.warning(
                "'keyboard' library not installed. "
                "Global hotkeys disabled."
            )
        except PermissionError:
            self._log.warning(
                "Insufficient permissions for global hotkeys. "
                "Try running as administrator/root."
            )
        except Exception as e:
            self._log.error(f"Failed to register hotkeys: {e}")
    
    def unregister_all(self):
        """Unregister all hotkeys."""
        if not self._registered:
            return
        
        try:
            import keyboard
            keyboard.unhook_all()
            self._registered = False
            self._log.info("All hotkeys unregistered")
        except Exception as e:
            self._log.error(f"Failed to unregister hotkeys: {e}")
    
    def set_callback(self, name: str, callback: Callable):
        """Set callback for a hotkey event.
        
        Args:
            name: One of 'toggle', 'stop', 'screenshot', 'voice'
            callback: Function to call
        """
        self._callbacks[name] = callback
    
    def _on_toggle_agent(self):
        """Toggle agent activation."""
        self._log.info("Hotkey: toggle_agent")
        if "toggle" in self._callbacks:
            threading.Thread(
                target=self._callbacks["toggle"],
                daemon=True,
            ).start()
    
    def _on_emergency_stop(self):
        """Emergency stop agent."""
        self._log.warning("Hotkey: emergency_stop")
        if "stop" in self._callbacks:
            threading.Thread(
                target=self._callbacks["stop"],
                daemon=True,
            ).start()
    
    def _on_capture_screen(self):
        """Capture screenshot."""
        self._log.info("Hotkey: capture_screen")
        if "screenshot" in self._callbacks:
            threading.Thread(
                target=self._callbacks["screenshot"],
                daemon=True,
            ).start()
    
    def _on_voice_input(self):
        """Start voice input."""
        self._log.info("Hotkey: voice_input")
        if "voice" in self._callbacks:
            threading.Thread(
                target=self._callbacks["voice"],
                daemon=True,
            ).start()
    
    @property
    def is_active(self) -> bool:
        return self._registered


class HotKeyListener:
    """Context manager for hotkey lifecycle."""
    
    def __init__(self):
        self._manager = HotkeyManager()
        self._log = logger.bind(component="hotkey_listener")
    
    def __enter__(self):
        self._manager.register_all()
        return self._manager
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self._manager.unregister_all()
        return False


# Global instance
hotkey_manager = HotkeyManager()
