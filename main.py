"""OmniControl - Main entry point.

Usage:
    python -m omnicontrol          # Launch UI
    python -m omnicontrol --cli    # Launch CLI mode
    python -m omnicontrol --voice  # Launch voice-only mode
"""

from __future__ import annotations

import sys
import argparse
import signal
from typing import Optional
from pathlib import Path
from loguru import logger

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.settings import config
from core.state import app_state
from core.security import security_guard
from core.screen_capture import screen_capture
from agent.agent import agent
from voice.voice import voice
from utils.hotkeys import hotkey_manager


def setup_signal_handlers():
    """Handle graceful shutdown with proper type hints."""
    from types import FrameType
    
    def handler(signum: int, frame: Optional[FrameType]) -> None:
        logger.info(f"Received signal {signum}, shutting down...")
        app_state.save_state()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, handler)
    signal.signal(signal.SIGTERM, handler)


def run_ui_mode():
    """Launch the graphical interface."""
    logger.info("Starting OmniControl in UI mode")
    
    from ui.app import create_ui
    
    # Initialize subsystems
    _init_subsystems()
    
    # Create and run UI
    ui = create_ui()
    
    # Set up hotkey callbacks
    hotkey_manager.set_callback("toggle", lambda: logger.info("Toggle via hotkey"))
    hotkey_manager.set_callback("stop", ui._on_stop)
    hotkey_manager.set_callback("screenshot", _quick_screenshot)
    hotkey_manager.set_callback("voice", _quick_voice)
    
    try:
        with hotkey_manager:
            ui.run()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    finally:
        app_state.save_state()


def run_cli_mode():
    """Launch command-line interface."""
    logger.info("Starting OmniControl in CLI mode")
    _init_subsystems()
    
    print("=" * 60)
    print("  OmniControl v{} - CLI Mode".format(config.version))
    print("=" * 60)
    print("Type your command or 'quit' to exit.")
    print("Hotkeys: {} (toggle), {} (stop)".format(
        config.hotkeys.toggle_agent,
        config.hotkeys.emergency_stop,
    ))
    print()
    
    import asyncio
    
    async def cli_loop():
        while True:
            try:
                user_input = input("Omni> ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ("quit", "exit", "q"):
                    print("Goodbye!")
                    break
                
                # Run agent
                print("Processing...")
                result = await agent.run(user_input)
                
                # Show result
                print(f"\nResult: {result.get('final_result', 'Done')}")
                print(f"Steps: {result.get('current_step', 0)}")
                print()
                
            except KeyboardInterrupt:
                print("\nInterrupted. Type 'quit' to exit.")
            except EOFError:
                break
    
    try:
        asyncio.run(cli_loop())
    finally:
        app_state.save_state()


def run_voice_mode():
    """Launch voice-only mode."""
    logger.info("Starting OmniControl in voice mode")
    _init_subsystems()
    
    print("=" * 60)
    print("  OmniControl v{} - Voice Mode".format(config.version))
    print("=" * 60)
    print("Speak your command. Say 'quit' to exit.")
    print()
    
    # TODO: Implement continuous voice recognition
    print("Voice mode: Placeholder - requires PyAudio for microphone input")
    print("Install with: pip install pyaudio")
    
    # Demo: speak a welcome message
    try:
        voice.speak("OmniControl ready. What would you like me to do?")
    except Exception as e:
        logger.warning(f"TTS not available: {e}")


def _init_subsystems():
    """Initialize all subsystems."""
    logger.info("Initializing OmniControl subsystems...")
    
    # Create data directories
    config.data_dir.mkdir(parents=True, exist_ok=True)
    config.log_dir.mkdir(parents=True, exist_ok=True)
    config.screenshots_dir.mkdir(parents=True, exist_ok=True)
    
    # Security
    logger.info(f"Security: supervised_mode={config.security.supervised_mode}")
    
    # Load previous state if exists
    state_file = config.data_dir / "state.json"
    if state_file.exists():
        try:
            app_state.load_state(state_file)
            logger.info("Previous state loaded")
        except Exception as e:
            logger.warning(f"Failed to load state: {e}")


def _quick_screenshot():
    """Quick screenshot via hotkey with retry logic."""
    from tenacity import retry, stop_after_attempt, wait_fixed
    
    @retry(stop=stop_after_attempt(3), wait=wait_fixed(0.5))
    def capture():
        img = screen_capture.capture_full()
        path = screen_capture.save_screenshot(img, prefix="hotkey")
        logger.info(f"Quick screenshot saved: {path}")
        return path
    
    try:
        capture()
    except Exception as e:
        logger.error(f"Screenshot failed after retries: {e}")


def _quick_voice():
    """Quick voice input via hotkey."""
    logger.info("Voice hotkey pressed - placeholder")


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="OmniControl - AI Computer Control Agent"
    )
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Run in CLI mode instead of UI",
    )
    parser.add_argument(
        "--voice",
        action="store_true",
        help="Run in voice-only mode",
    )
    parser.add_argument(
        "--provider",
        type=str,
        choices=["ollama", "openai", "anthropic", "google"],
        help="Override vision provider",
    )
    parser.add_argument(
        "--supervised",
        action="store_true",
        default=True,
        help="Enable supervised mode (default)",
    )
    parser.add_argument(
        "--no-supervised",
        action="store_true",
        help="Disable supervised mode (DANGEROUS)",
    )
    
    return parser.parse_args()


def main():
    """Main entry point."""
    args = parse_args()
    
    # Apply overrides
    if args.provider:
        config.vision.provider = args.provider
    
    if args.no_supervised:
        logger.warning("SUPERVISED MODE DISABLED - THIS IS DANGEROUS!")
        config.security.supervised_mode = False
    
    # Setup signal handlers
    setup_signal_handlers()
    
    # Run appropriate mode
    if args.voice:
        run_voice_mode()
    elif args.cli:
        run_cli_mode()
    else:
        run_ui_mode()


if __name__ == "__main__":
    main()
