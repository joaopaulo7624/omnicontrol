"""GUI Control module - Mouse and keyboard automation.

Uses pyautogui for cross-platform control, with uiautomation for Windows-specific features.
"""

from __future__ import annotations

import time
import platform
from typing import Optional
from loguru import logger

import pyautogui

from config.settings import config


# Configure pyautogui safety
pyautogui.FAILSAFE = True  # Move mouse to corner to abort
pyautogui.PAUSE = 0.1  # Small delay between actions


class MouseController:
    """Precise mouse control."""
    
    def __init__(self):
        self._log = logger.bind(component="mouse")
        self._current_x, self._current_y = pyautogui.position()
    
    @property
    def position(self) -> tuple[int, int]:
        """Get current mouse position."""
        self._current_x, self._current_y = pyautogui.position()
        return self._current_x, self._current_y
    
    def move_to(
        self,
        x: int,
        y: int,
        duration: float = 0.3,
        tween: bool = True
    ):
        """Move mouse to absolute position.
        
        Args:
            x: Target X coordinate
            y: Target Y coordinate
            duration: Animation duration in seconds
            tween: Use easing animation
        """
        try:
            if tween:
                pyautogui.moveTo(x, y, duration=duration)
            else:
                pyautogui.moveTo(x, y)
            
            self._current_x, self._current_y = x, y
            self._log.debug(f"Mouse moved to ({x}, {y})")
            
        except Exception as e:
            self._log.error(f"Failed to move mouse: {e}")
            raise
    
    def move_relative(self, dx: int, dy: int, duration: float = 0.2):
        """Move mouse relative to current position."""
        try:
            pyautogui.move(dx, dy, duration=duration)
            self._current_x += dx
            self._current_y += dy
            self._log.debug(f"Mouse moved relative ({dx:+d}, {dy:+d})")
        except Exception as e:
            self._log.error(f"Failed to move mouse relatively: {e}")
            raise
    
    def click(
        self,
        x: Optional[int] = None,
        y: Optional[int] = None,
        button: str = "left",
        clicks: int = 1,
        interval: float = 0.1
    ):
        """Click at position (or current position if x,y not provided).
        
        Args:
            x: X coordinate (optional)
            y: Y coordinate (optional)
            button: 'left', 'right', or 'middle'
            clicks: Number of clicks (2 for double-click)
            interval: Interval between multiple clicks
        """
        try:
            if x is not None and y is not None:
                self.move_to(x, y, duration=0.2)
            
            pyautogui.click(
                button=button,
                clicks=clicks,
                interval=interval
            )
            
            self._log.info(f"Mouse clicked: {button} x{clicks}")
            
        except Exception as e:
            self._log.error(f"Failed to click: {e}")
            raise
    
    def double_click(self, x: Optional[int] = None, y: Optional[int] = None):
        """Double-click at position."""
        self.click(x, y, clicks=2)
    
    def right_click(self, x: Optional[int] = None, y: Optional[int] = None):
        """Right-click at position."""
        self.click(x, y, button="right")
    
    def drag_to(
        self,
        x: int,
        y: int,
        duration: float = 0.5,
        button: str = "left"
    ):
        """Drag from current position to target.
        
        Args:
            x: Target X
            y: Target Y
            duration: Drag duration
            button: Which button to drag with
        """
        try:
            pyautogui.drag(x, y, duration=duration, button=button)
            self._log.info(f"Dragged to ({x}, {y})")
        except Exception as e:
            self._log.error(f"Failed to drag: {e}")
            raise
    
    def scroll(
        self,
        amount: int,
        x: Optional[int] = None,
        y: Optional[int] = None
    ):
        """Scroll the mouse wheel.
        
        Args:
            amount: Positive = up, Negative = down
            x: Optional X to scroll at
            y: Optional Y to scroll at
        """
        try:
            pyautogui.scroll(amount, x=x, y=y)
            self._log.debug(f"Scrolled: {amount:+d}")
        except Exception as e:
            self._log.error(f"Failed to scroll: {e}")
            raise
    
    def hscroll(self, amount: int):
        """Horizontal scroll."""
        try:
            pyautogui.hscroll(amount)
            self._log.debug(f"HScrolled: {amount:+d}")
        except Exception as e:
            self._log.error(f"Failed to hscroll: {e}")
            raise


class KeyboardController:
    """Keyboard input automation."""
    
    def __init__(self):
        self._log = logger.bind(component="keyboard")
    
    def type_text(self, text: str, interval: float = 0.02):
        """Type text character by character.
        
        Args:
            text: Text to type
            interval: Delay between keystrokes
        """
        try:
            pyautogui.typewrite(text, interval=interval)
            self._log.info(f"Typed: {text[:50]}{'...' if len(text) > 50 else ''}")
        except Exception as e:
            self._log.error(f"Failed to type text: {e}")
            raise
    
    def press_key(self, key: str, presses: int = 1, interval: float = 0.1):
        """Press a single key.
        
        Args:
            key: Key name (e.g., 'enter', 'tab', 'escape')
            presses: Number of times to press
            interval: Delay between presses
        """
        try:
            pyautogui.press(key, presses=presses, interval=interval)
            self._log.debug(f"Pressed key: {key} x{presses}")
        except Exception as e:
            self._log.error(f"Failed to press key: {e}")
            raise
    
    def hotkey(self, *keys: str, interval: float = 0.1):
        """Press a key combination (e.g., ctrl+c).
        
        Args:
            keys: Keys to press together
            interval: Delay between key presses in the combo
        """
        try:
            pyautogui.hotkey(*keys, interval=interval)
            self._log.debug(f"Hotkey: {'+'.join(keys)}")
        except Exception as e:
            self._log.error(f"Failed to press hotkey: {e}")
            raise
    
    def key_down(self, key: str):
        """Hold a key down."""
        try:
            pyautogui.keyDown(key)
            self._log.debug(f"Key down: {key}")
        except Exception as e:
            self._log.error(f"Failed key down: {e}")
            raise
    
    def key_up(self, key: str):
        """Release a key."""
        try:
            pyautogui.keyUp(key)
            self._log.debug(f"Key up: {key}")
        except Exception as e:
            self._log.error(f"Failed key up: {e}")
            raise
    
    def paste_text(self, text: str):
        """Paste text using clipboard (faster for large text).
        
        Uses system clipboard.
        """
        try:
            import pyperclip
            pyperclip.copy(text)
            # Use platform-specific paste hotkey
            if platform.system() == "Darwin":
                self.hotkey("command", "v")
            else:
                self.hotkey("ctrl", "v")
            self._log.info(f"Pasted text: {text[:50]}{'...' if len(text) > 50 else ''}")
        except ImportError:
            self._log.warning("pyperclip not installed, falling back to typewrite")
            self.type_text(text)
        except Exception as e:
            self._log.error(f"Failed to paste text: {e}")
            raise


class WindowsUIAutomation:
    """Windows-specific UI Automation using uiautomation library.
    
    Provides more precise control for Windows applications.
    Only available on Windows.
    """
    
    def __init__(self):
        self._log = logger.bind(component="uia")
        self._available = False
        
        if platform.system() == "Windows":
            try:
                import uiautomation as auto
                self._auto = auto
                self._available = True
                self._log.info("UIAutomation initialized (Windows)")
            except ImportError:
                self._log.warning("uiautomation not installed, falling back to pyautogui")
        else:
            self._log.debug("UIAutomation not available on this platform")
    
    @property
    def is_available(self) -> bool:
        return self._available
    
    def get_focused_element(self) -> Optional[str]:
        """Get the currently focused UI element."""
        if not self._available:
            return None
        try:
            element = self._auto.GetFocusedControl()
            return element.Name
        except Exception as e:
            self._log.warning(f"Failed to get focused element: {e}")
            return None
    
    def find_window(
        self,
        name: Optional[str] = None,
        class_name: Optional[str] = None
    ) -> Optional[object]:
        """Find a window by name or class."""
        if not self._available:
            return None
        try:
            if name:
                return self._auto.WindowControl(searchDepth=1, Name=name)
            elif class_name:
                return self._auto.WindowControl(searchDepth=1, ClassName=class_name)
        except Exception as e:
            self._log.warning(f"Failed to find window: {e}")
            return None
    
    def click_element_by_name(
        self,
        element_name: str,
        window: Optional[object] = None
    ) -> bool:
        """Click a UI element by its name."""
        if not self._available:
            return False
        try:
            search_scope = window if window else self._auto
            element = search_scope.ButtonControl(Name=element_name)
            if element.Exists():
                element.Click()
                self._log.info(f"Clicked element: {element_name}")
                return True
            return False
        except Exception as e:
            self._log.warning(f"Failed to click element: {e}")
            return False
    
    def get_all_text(self, window: Optional[object] = None) -> str:
        """Get all text from a window/element."""
        if not self._available:
            return ""
        try:
            search_scope = window if window else self._auto
            return search_scope.TextControl().Name
        except Exception as e:
            self._log.warning(f"Failed to get text: {e}")
            return ""


# Global controller instances
mouse = MouseController()
keyboard = KeyboardController()
uia = WindowsUIAutomation()


def wait(seconds: float = 1.0):
    """Wait for specified seconds."""
    logger.bind(component="control").debug(f"Waiting {seconds}s")
    time.sleep(seconds)


def get_screen_size() -> tuple[int, int]:
    """Get screen dimensions."""
    return pyautogui.size()
