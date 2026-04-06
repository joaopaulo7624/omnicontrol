"""Screen capture module using mss for fast, cross-platform screenshots."""

from __future__ import annotations

import io
from pathlib import Path
from datetime import datetime
from typing import Optional
from PIL import Image
import mss
import mss.tools
import numpy as np
from loguru import logger

from config.settings import config


class ScreenCapture:
    """Fast screen capture using mss library.
    
    Features:
    - Cross-platform (Windows, Linux, macOS)
    - Very fast capture (< 50ms typical)
    - Monitor selection support
    - Region-specific capture
    - Auto-save to disk
    """
    
    def __init__(self):
        self._sct = mss.mss()
        self._log = logger.bind(component="screen_capture")
        self._screenshot_count = 0
        
        # Ensure screenshot directory exists
        config.screenshots_dir.mkdir(parents=True, exist_ok=True)
        
        self._log.info(
            f"ScreenCapture initialized. "
            f"Monitors: {len(self._sct.monitors)}"
        )
    
    def capture_full(self, monitor: int = 1) -> Image.Image:
        """Capture full screen of specified monitor.
        
        Args:
            monitor: Monitor index (0 = all monitors combined, 1+ = individual)
            
        Returns:
            PIL Image of the screenshot
        """
        try:
            monitor_config = self._sct.monitors[monitor]
            screenshot = self._sct.grab(monitor_config)
            
            # Convert to PIL Image
            img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
            
            # Resize if exceeds max size
            max_w, max_h = config.screenshot_max_size
            if img.width > max_w or img.height > max_h:
                img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
            
            self._log.debug(
                f"Captured full screen: {img.width}x{img.height}"
            )
            return img
            
        except Exception as e:
            self._log.error(f"Failed to capture full screen: {e}")
            raise
    
    def capture_region(self, x: int, y: int, width: int, height: int) -> Image.Image:
        """Capture a specific region of the primary monitor.
        
        Args:
            x: Left coordinate
            y: Top coordinate
            width: Region width
            height: Region height
            
        Returns:
            PIL Image of the region
        """
        try:
            region = {
                "left": x,
                "top": y,
                "width": width,
                "height": height,
            }
            
            screenshot = self._sct.grab(region)
            img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
            
            self._log.debug(f"Captured region: ({x},{y}) {width}x{height}")
            return img
            
        except Exception as e:
            self._log.error(f"Failed to capture region: {e}")
            raise
    
    def capture_as_array(self, monitor: int = 1) -> np.ndarray:
        """Capture screen and return as numpy array.
        
        Useful for OpenCV processing or ML model input.
        
        Returns:
            numpy array in BGR format (OpenCV compatible)
        """
        img = self.capture_full(monitor)
        return np.array(img)[:, :, ::-1]  # RGB to BGR
    
    def save_screenshot(
        self,
        image: Image.Image,
        prefix: str = "screenshot",
        save_dir: Path | None = None
    ) -> Path:
        """Save screenshot to disk with auto-generated filename.
        
        Args:
            image: PIL Image to save
            prefix: Filename prefix
            save_dir: Directory to save in (default: config.screenshots_dir)
            
        Returns:
            Path to saved file
        """
        save_dir = save_dir or config.screenshots_dir
        save_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
        self._screenshot_count += 1
        filename = f"{prefix}_{timestamp}_{self._screenshot_count}.png"
        filepath = save_dir / filename
        
        # Save with configured quality
        image.save(filepath, "PNG", optimize=True)
        
        self._log.debug(f"Screenshot saved: {filepath}")
        return filepath
    
    def get_monitor_info(self, monitor: int = 1) -> dict:
        """Get information about a monitor.
        
        Returns:
            Dict with monitor dimensions and position
        """
        try:
            return self._sct.monitors[monitor]
        except IndexError:
            self._log.warning(f"Monitor {monitor} not found")
            return {}
    
    def get_primary_monitor_info(self) -> dict:
        """Get info about the primary monitor (index 1)."""
        return self.get_monitor_info(1)
    
    @staticmethod
    def image_to_base64(image: Image.Image, format: str = "PNG") -> str:
        """Convert PIL Image to base64 string.
        
        Useful for sending to LLM APIs.
        """
        import base64
        buffer = io.BytesIO()
        image.save(buffer, format=format)
        return base64.b64encode(buffer.getvalue()).decode("utf-8")
    
    @staticmethod
    def image_to_bytes(image: Image.Image, format: str = "PNG") -> bytes:
        """Convert PIL Image to bytes."""
        buffer = io.BytesIO()
        image.save(buffer, format=format)
        buffer.seek(0)
        return buffer.getvalue()


# Global screen capture instance
screen_capture = ScreenCapture()
