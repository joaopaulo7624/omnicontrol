"""OmniControl UI - Modern interface using CustomTkinter.

Provides:
- Chat-like input for commands
- Status display
- Action log viewer
- Screenshot preview
- Voice input button
- Emergency stop button
"""

from __future__ import annotations

import threading
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Optional
from loguru import logger

import customtkinter as ctk
from PIL import Image, ImageTk

from config.settings import config
from core.state import app_state
from agent.agent import agent


class OmniControlUI:
    """Main UI window for OmniControl."""
    
    def __init__(self):
        self._log = logger.bind(component="ui")
        self._root: Optional[ctk.CTk] = None
        self._is_running = False
        
        # UI components
        self._text_input: Optional[ctk.CTkTextbox] = None
        self._output_frame: Optional[ctk.CTkScrollableFrame] = None
        self._status_label: Optional[ctk.CTkLabel] = None
        self._action_log_text: Optional[ctk.CTkTextbox] = None
        self._screenshot_label: Optional[ctk.CTkLabel] = None
        self._voice_btn: Optional[ctk.CTkButton] = None
        self._send_btn: Optional[ctk.CTkButton] = None
        self._stop_btn: Optional[ctk.CTkButton] = None
        
        # Screenshots cache
        self._current_screenshot = None
        
    def run(self):
        """Start the UI main loop."""
        self._log.info("Starting OmniControl UI")
        
        # Configure CustomTkinter
        ctk.set_appearance_mode(config.ui.theme)  # "dark" or "light"
        ctk.set_default_color_theme(config.ui.color_theme)  # "blue", "green", "dark-blue"
        
        # Create main window
        self._root = ctk.CTk()
        self._root.title(f"OmniControl v{config.version}")
        self._root.geometry(f"{config.ui.window_width}x{config.ui.window_height}")
        self._root.minsize(700, 500)
        
        # Build layout
        self._build_ui()
        
        # Set up agent callbacks
        agent.set_confirmation_callback(self._confirm_action)
        agent.set_status_callback(self._update_status)
        
        # Start periodic update
        self._is_running = True
        self._periodic_update()
        
        # Run
        self._log.info("UI ready")
        self._root.mainloop()
    
    def _build_ui(self):
        """Build the UI layout."""
        # Configure grid
        self._root.grid_rowconfigure(0, weight=0)  # Status bar
        self._root.grid_rowconfigure(1, weight=1)  # Main content
        self._root.grid_rowconfigure(2, weight=0)  # Input area
        
        # Left-right split
        self._root.grid_columnconfigure(0, weight=3)  # Main panel
        self._root.grid_columnconfigure(1, weight=1)  # Sidebar
        
        # ===== STATUS BAR =====
        status_frame = ctk.CTkFrame(self._root, height=40)
        status_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        self._status_label = ctk.CTkLabel(
            status_frame,
            text="● Ready",
            font=("Segoe UI", 13, "bold"),
        )
        self._status_label.pack(side="left", padx=10, pady=5)
        
        # Stats label
        self._stats_label = ctk.CTkLabel(
            status_frame,
            text="Actions: 0",
            font=("Segoe UI", 11),
            text_color="gray",
        )
        self._stats_label.pack(side="right", padx=10)
        
        # ===== MAIN PANEL (left) =====
        main_frame = ctk.CTkFrame(self._root)
        main_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        main_frame.grid_rowconfigure(0, weight=2)  # Output
        main_frame.grid_rowconfigure(1, weight=1)  # Action log
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Output area (chat-like)
        output_container = ctk.CTkFrame(main_frame)
        output_container.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        output_container.grid_rowconfigure(0, weight=0)
        output_container.grid_rowconfigure(1, weight=1)
        output_container.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            output_container,
            text="Agent Output",
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=10, pady=5)
        
        self._output_text = ctk.CTkTextbox(
            output_container,
            font=("Consolas", config.ui.font_size),
            wrap="word",
        )
        self._output_text.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        self._output_text.configure(state="disabled")
        
        # Action log
        log_container = ctk.CTkFrame(main_frame)
        log_container.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        log_container.grid_rowconfigure(0, weight=0)
        log_container.grid_rowconfigure(1, weight=1)
        log_container.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            log_container,
            text="Action Log",
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=10, pady=5)
        
        self._action_log_text = ctk.CTkTextbox(
            log_container,
            font=("Consolas", config.ui.font_size - 1),
            wrap="word",
        )
        self._action_log_text.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        self._action_log_text.configure(state="disabled")
        
        # ===== SIDEBAR (right) =====
        sidebar = ctk.CTkFrame(self._root)
        sidebar.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
        sidebar.grid_rowconfigure(0, weight=0)  # Screenshot
        sidebar.grid_rowconfigure(1, weight=1)  # Info
        sidebar.grid_columnconfigure(0, weight=1)
        
        # Screenshot preview
        if config.ui.show_screenshot_preview:
            ss_container = ctk.CTkFrame(sidebar)
            ss_container.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
            
            ctk.CTkLabel(
                ss_container,
                text="Screen Preview",
                font=("Segoe UI", 12, "bold"),
            ).pack(pady=5)
            
            self._screenshot_label = ctk.CTkLabel(ss_container, text="")
            self._screenshot_label.pack(pady=5)
        
        # Info panel
        info_container = ctk.CTkFrame(sidebar)
        info_container.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        info_container.grid_rowconfigure(0, weight=0)
        info_container.grid_rowconfigure(1, weight=1)
        
        ctk.CTkLabel(
            info_container,
            text="Session Info",
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=10, pady=5)
        
        self._info_text = ctk.CTkTextbox(
            info_container,
            font=("Consolas", config.ui.font_size - 1),
            wrap="word",
        )
        self._info_text.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        self._info_text.configure(state="disabled")
        self._update_info()
        
        # ===== INPUT AREA (bottom) =====
        input_frame = ctk.CTkFrame(self._root)
        input_frame.grid(row=2, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        input_frame.grid_columnconfigure(0, weight=1)
        
        # Voice button
        self._voice_btn = ctk.CTkButton(
            input_frame,
            text="🎤",
            width=45,
            command=self._on_voice_input,
            font=("Segoe UI", 16),
        )
        self._voice_btn.grid(row=0, column=0, padx=5, pady=5)
        
        # Text input
        self._text_input = ctk.CTkTextbox(
            input_frame,
            height=60,
            font=("Consolas", config.ui.font_size),
        )
        self._text_input.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        self._text_input.bind("<Return>", self._on_send)
        self._text_insert("Type your command here...\n")
        self._text_input.bind("<FocusIn>", self._on_input_focus)
        self._text_input.bind("<FocusOut>", self._on_input_unfocus)
        
        # Send button
        self._send_btn = ctk.CTkButton(
            input_frame,
            text="▶ Send",
            width=80,
            command=self._on_send_click,
            font=("Segoe UI", 13, "bold"),
        )
        self._send_btn.grid(row=0, column=2, padx=5, pady=5)
        
        # Stop button
        self._stop_btn = ctk.CTkButton(
            input_frame,
            text="⏹ Stop",
            width=80,
            fg_color="red",
            hover_color="darkred",
            command=self._on_stop,
            font=("Segoe UI", 13, "bold"),
        )
        self._stop_btn.grid(row=0, column=3, padx=5, pady=5)
    
    # ========== Text Output Helpers ==========
    
    def _text_insert(self, text: str):
        """Insert text into the output area."""
        self._output_text.configure(state="normal")
        self._output_text.insert("end", text)
        self._output_text.configure(state="disabled")
        self._output_text.see("end")
    
    def _append_output(self, text: str, prefix: str = ""):
        """Append formatted text to output."""
        self._output_text.configure(state="normal")
        if prefix:
            timestamp = datetime.now().strftime("%H:%M:%S")
            self._output_text.insert("end", f"[{timestamp}] {prefix}: {text}\n\n")
        else:
            self._output_text.insert("end", f"{text}\n\n")
        self._output_text.configure(state="disabled")
        self._output_text.see("end")
    
    def _append_action_log(self, text: str):
        """Append to action log."""
        self._action_log_text.configure(state="normal")
        timestamp = datetime.now().strftime("%H:%M:%S")
        self._action_log_text.insert("end", f"[{timestamp}] {text}\n")
        self._action_log_text.configure(state="disabled")
        self._action_log_text.see("end")
    
    # ========== Event Handlers ==========
    
    def _on_input_focus(self, event):
        """Clear placeholder on focus."""
        current = self._text_input.get("1.0", "end-1c").strip()
        if current == "Type your command here...":
            self._text_input.delete("1.0", "end")
    
    def _on_input_unfocus(self, event):
        """Restore placeholder if empty."""
        current = self._text_input.get("1.0", "end-1c").strip()
        if not current:
            self._text_input.insert("1.0", "Type your command here...\n")
    
    def _on_send(self, event):
        """Handle Enter key press."""
        if event.state & 0x4:  # Ctrl+Enter
            self._on_send_click()
        else:
            # Just add newline
            return "break"  # Prevent default
    
    def _on_send_click(self):
        """Handle send button click."""
        text = self._text_input.get("1.0", "end-1c").strip()
        
        if not text or text == "Type your command here...":
            return
        
        # Clear input
        self._text_input.delete("1.0", "end")
        
        # Show user input
        self._append_output(text, "You")
        
        # Run agent in background thread
        threading.Thread(
            target=self._run_agent,
            args=(text,),
            daemon=True,
        ).start()
    
    def _on_voice_input(self):
        """Handle voice input button."""
        self._append_output("🎤 Listening...", "Voice")
        
        # TODO: Implement actual voice recording
        # For now, show placeholder message
        self._append_output(
            "Voice input: Recording and transcription "
            "requires PyAudio. Install with: pip install pyaudio",
            "System",
        )
    
    def _on_stop(self):
        """Handle emergency stop."""
        agent.stop()
        self._update_status("Stopped by user", "red")
        self._append_output("⏹ Agent stopped by user", "System")
    
    # ========== Agent Integration ==========
    
    def _run_agent(self, user_input: str):
        """Run the agent in a background thread."""
        try:
            self._update_status("Processing...", "orange")
            self._append_output("🤔 Thinking...", "Agent")
            
            # Run async agent
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(agent.run(user_input))
            loop.close()
            
            # Show result
            final = result.get("final_result", "Completed")
            self._append_output(f"✅ {final}", "Agent")
            self._update_status("Ready", "green")
            
            # Update action log
            self._update_action_log()
            
        except Exception as e:
            self._log.error(f"Agent run failed: {e}")
            self._append_output(f"❌ Error: {e}", "System")
            self._update_status("Error", "red")
    
    async def _confirm_action(self, action_msg: str) -> str:
        """Show confirmation dialog and wait for user response.
        
        This runs in the agent thread, needs to communicate with UI thread.
        For simplicity, auto-approves with a log entry.
        TODO: Implement proper modal dialog with threading sync.
        """
        self._append_output(
            f"⚠️ Confirmation needed:\n{action_msg}",
            "Security",
        )
        
        # For now, auto-approve (dev mode)
        # In production, this would show a modal and wait
        return "approved"
    
    def _update_status(self, message: str, color: str = ""):
        """Update the status bar."""
        if not self._status_label:
            return
        
        color_map = {
            "green": "green",
            "red": "red",
            "orange": "orange",
            "": config.ui.color_theme,
        }
        actual_color = color_map.get(color, config.ui.color_theme)
        
        # Thread-safe update
        if self._root:
            self._root.after(0, lambda: self._status_label.configure(
                text=f"● {message}",
                text_color=actual_color,
            ))
    
    def _update_action_log(self):
        """Update the action log display."""
        recent = app_state.get_recent_actions(20)
        
        self._action_log_text.configure(state="normal")
        self._action_log_text.delete("1.0", "end")
        
        for action in recent:
            icon = "✓" if action.success else "✗"
            duration = f" ({action.duration_ms}ms)" if action.duration_ms else ""
            line = f"[{icon}] {action.action_type}: {action.description}{duration}\n"
            self._action_log_text.insert("end", line)
        
        self._action_log_text.configure(state="disabled")
        self._action_log_text.see("end")
    
    def _update_info(self):
        """Update the session info panel."""
        stats = app_state.get_stats()
        
        info_text = (
            f"State: {stats['state']}\n"
            f"Task: {stats['current_task'] or 'None'}\n"
            f"Plan steps: {stats['plan_steps']}\n"
            f"Total actions: {stats['total_actions']}\n"
            f"Success: {stats['success_count']}\n"
            f"Errors: {stats['error_count']}\n"
            f"Session: {stats['session_duration']}\n"
        )
        
        if self._info_text and self._root:
            self._root.after(0, lambda: self._update_info_text(info_text))
    
    def _update_info_text(self, text: str):
        """Helper to update info text thread-safely."""
        self._info_text.configure(state="normal")
        self._info_text.delete("1.0", "end")
        self._info_text.insert("1.0", text)
        self._info_text.configure(state="disabled")
        
        # Update stats label
        stats = app_state.get_stats()
        self._stats_label.configure(text=f"Actions: {stats['total_actions']}")
    
    def _periodic_update(self):
        """Periodic UI update."""
        if self._is_running:
            self._update_action_log()
            self._update_info()
            self._root.after(2000, self._periodic_update)  # Every 2 seconds
    
    def stop(self):
        """Stop the UI."""
        self._is_running = False
        if self._root:
            self._root.quit()


def create_ui() -> OmniControlUI:
    """Create and return the UI instance."""
    return OmniControlUI()
