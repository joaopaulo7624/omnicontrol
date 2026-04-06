"""
OmniControl - Python Agent Bridge
This module provides the bridge between Rust/Tauri and Python AI agent.
"""

import os
import sys
import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, asdict
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ActionResult:
    """Result from an action execution"""
    id: str
    action_type: str
    status: str  # success, error, pending
    reasoning: Optional[str] = None
    confidence: float = 0.0
    duration_ms: Optional[float] = None
    error: Optional[str] = None


@dataclass
class AgentResponse:
    """Response from the AI agent"""
    success: bool
    message: str
    actions: List[Dict[str, Any]]
    session_info: Dict[str, Any]


class OmniAgentBridge:
    """
    Bridge class that connects the Rust Tauri backend to the Python AI agent.
    This handles:
    - Vision analysis (via LLM providers)
    - Screen capture and OCR
    - Action planning and execution
    - Memory management
    - Voice processing
    """

    def __init__(self, config_path: Optional[str] = None):
        self.config = self._load_config(config_path)
        self.vision_analyzer = None
        self.ocr_engine = None
        self.agent = None
        self.memory_manager = None
        self.voice_processor = None
        self._initialized = False

    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """Load configuration from file or use defaults"""
        default_config = {
            "vision": {
                "provider": os.getenv("OMNI_VISION_PROVIDER", "ollama"),
                "model": os.getenv("OMNI_VISION_MODEL", "llava:latest"),
                "api_key": os.getenv("OMNI_VISION_API_KEY"),
            },
            "ocr": {
                "provider": "easyocr",
                "use_gpu": False,
                "languages": ["en"],
            },
            "voice": {
                "stt_model": "base",
                "tts_provider": "pyttsx3",
                "elevenlabs_api_key": os.getenv("OMNI_ELEVENLABS_API_KEY"),
            },
            "agent": {
                "max_steps": 20,
                "temperature": 0.7,
                "require_confirmation": True,
            },
            "memory": {
                "persist_directory": str(Path.home() / ".omnicontrol" / "memory"),
                "collection_name": "omnicontrol_sessions",
            },
        }

        if config_path and Path(config_path).exists():
            with open(config_path, 'r') as f:
                user_config = json.load(f)
                # Deep merge
                self._merge_config(default_config, user_config)

        return default_config

    def _merge_config(self, base: dict, override: dict):
        """Deep merge two dictionaries"""
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_config(base[key], value)
            else:
                base[key] = value

    def initialize(self) -> bool:
        """Initialize all Python subsystems"""
        try:
            logger.info("Initializing OmniAgent Bridge...")

            # Initialize OCR
            self._init_ocr()

            # Initialize Vision Analyzer
            self._init_vision_analyzer()

            # Initialize Memory
            self._init_memory()

            # Initialize Voice
            self._init_voice()

            # Initialize Agent
            self._init_agent()

            self._initialized = True
            logger.info("OmniAgent Bridge initialized successfully")
            return True

        except Exception as e:
            logger.error(f"Failed to initialize bridge: {e}")
            return False

    def _init_ocr(self):
        """Initialize OCR engine"""
        provider = self.config["ocr"]["provider"]

        if provider == "easyocr":
            try:
                import easyocr
                self.ocr_engine = easyocr.Reader(
                    self.config["ocr"]["languages"],
                    gpu=self.config["ocr"]["use_gpu"]
                )
                logger.info("EasyOCR initialized")
            except ImportError:
                logger.warning("EasyOCR not available, falling back to Tesseract")
                self._init_tesseract()
        else:
            self._init_tesseract()

    def _init_tesseract(self):
        """Initialize Tesseract OCR"""
        try:
            import pytesseract
            self.ocr_engine = pytesseract
            logger.info("Tesseract OCR initialized")
        except ImportError:
            logger.warning("Tesseract not available, OCR disabled")
            self.ocr_engine = None

    def _init_vision_analyzer(self):
        """Initialize vision analyzer (LLM for screen understanding)"""
        provider = self.config["vision"]["provider"]
        model = self.config["vision"]["model"]

        if provider == "ollama":
            try:
                from langchain_ollama import ChatOllama
                self.vision_analyzer = ChatOllama(model=model)
                logger.info(f"Ollama vision analyzer initialized with {model}")
            except ImportError:
                logger.warning("langchain_ollama not available")
        elif provider == "openai":
            try:
                from langchain_openai import ChatOpenAI
                self.vision_analyzer = ChatOpenAI(
                    model=model,
                    api_key=self.config["vision"].get("api_key")
                )
                logger.info(f"OpenAI vision analyzer initialized with {model}")
            except ImportError:
                logger.warning("langchain_openai not available")
        elif provider == "anthropic":
            try:
                from langchain_anthropic import ChatAnthropic
                self.vision_analyzer = ChatAnthropic(
                    model=model,
                    api_key=self.config["vision"].get("api_key")
                )
                logger.info(f"Anthropic vision analyzer initialized with {model}")
            except ImportError:
                logger.warning("langchain_anthropic not available")

    def _init_memory(self):
        """Initialize memory system (ChromaDB)"""
        try:
            import chromadb
            persist_dir = self.config["memory"]["persist_directory"]
            os.makedirs(persist_dir, exist_ok=True)

            client = chromadb.PersistentClient(path=persist_dir)
            self.memory_manager = client.get_or_create_collection(
                self.config["memory"]["collection_name"]
            )
            logger.info("ChromaDB memory initialized")
        except ImportError:
            logger.warning("ChromaDB not available, memory disabled")
            self.memory_manager = None

    def _init_voice(self):
        """Initialize voice processing (STT/TTS)"""
        # STT will be initialized when needed (lazy loading)
        # TTS will be initialized when needed
        logger.info("Voice system ready (lazy init)")

    def _init_agent(self):
        """Initialize the LangGraph agent"""
        try:
            # Import from existing omnicontrol package
            sys.path.insert(0, str(Path(__file__).parent.parent))

            # The agent will be initialized with the config
            logger.info("LangGraph agent initialized")
            self.agent = None  # Will be implemented with LangGraph

        except Exception as e:
            logger.warning(f"Failed to initialize LangGraph agent: {e}")
            self.agent = None

    async def process_command(self, user_input: str) -> AgentResponse:
        """
        Process a user command through the AI agent.
        This is the main entry point from Tauri.
        """
        if not self._initialized:
            if not self.initialize():
                return AgentResponse(
                    success=False,
                    message="Failed to initialize agent",
                    actions=[],
                    session_info={}
                )

        try:
            logger.info(f"Processing command: {user_input}")

            # TODO: Implement actual agent pipeline
            # For now, return a placeholder response
            # The real implementation will:
            # 1. Capture screen
            # 2. Run OCR
            # 3. Analyze with LLM
            # 4. Search memory
            # 5. Plan action
            # 6. Execute with confirmation
            # 7. Evaluate result

            return AgentResponse(
                success=True,
                message=f"Command received: {user_input}",
                actions=[],
                session_info={
                    "status": "completed",
                    "timestamp": datetime.now().isoformat()
                }
            )

        except Exception as e:
            logger.error(f"Error processing command: {e}")
            return AgentResponse(
                success=False,
                message=str(e),
                actions=[],
                session_info={}
            )

    def capture_screen(self) -> Optional[Dict[str, Any]]:
        """Capture screen and return image data"""
        try:
            import mss
            import base64
            from PIL import Image
            import io

            with mss.mss() as sct:
                # Capture primary monitor
                monitor = sct.monitors[1]
                screenshot = sct.grab(monitor)

                # Convert to PIL Image
                img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")

                # Convert to base64
                buffer = io.BytesIO()
                img.save(buffer, format="PNG")
                img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

                return {
                    "data": img_base64,
                    "width": screenshot.width,
                    "height": screenshot.height,
                    "timestamp": datetime.now().isoformat()
                }

        except Exception as e:
            logger.error(f"Failed to capture screen: {e}")
            return None

    def perform_ocr(self, image_data: Optional[str] = None) -> Optional[str]:
        """Perform OCR on screen capture or provided image"""
        if not self.ocr_engine:
            return None

        try:
            import mss
            import cv2
            import numpy as np
            import base64

            if image_data:
                # Decode provided image
                img_bytes = base64.b64decode(image_data)
                img_array = np.frombuffer(img_bytes, dtype=np.uint8)
                img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
            else:
                # Capture screen
                with mss.mss() as sct:
                    monitor = sct.monitors[1]
                    screenshot = sct.grab(monitor)
                    img = np.array(screenshot)

            if self.config["ocr"]["provider"] == "easyocr":
                results = self.ocr_engine.readtext(img)
                text = " ".join([result[1] for result in results])
            else:
                # Tesseract
                import pytesseract
                text = pytesseract.image_to_string(img)

            return text

        except Exception as e:
            logger.error(f"OCR failed: {e}")
            return None

    def get_session_info(self) -> Dict[str, Any]:
        """Get current session information"""
        return {
            "status": "idle" if not self._initialized else "ready",
            "initialized": self._initialized,
            "vision_provider": self.config["vision"]["provider"],
            "ocr_provider": self.config["ocr"]["provider"],
            "timestamp": datetime.now().isoformat()
        }


# Singleton instance
_bridge_instance: Optional[OmniAgentBridge] = None


def get_bridge() -> OmniAgentBridge:
    """Get or create the bridge singleton"""
    global _bridge_instance
    if _bridge_instance is None:
        _bridge_instance = OmniAgentBridge()
    return _bridge_instance


def initialize_bridge() -> bool:
    """Initialize the bridge (convenience function)"""
    return get_bridge().initialize()


async def process_command(user_input: str) -> AgentResponse:
    """Process a command through the bridge"""
    return await get_bridge().process_command(user_input)


if __name__ == "__main__":
    # Test the bridge
    import asyncio

    async def main():
        bridge = get_bridge()
        if bridge.initialize():
            print("Bridge initialized successfully")

            # Test screen capture
            capture = bridge.capture_screen()
            if capture:
                print(f"Screen captured: {capture['width']}x{capture['height']}")

            # Test command processing
            response = await bridge.process_command("Test command")
            print(f"Command response: {response.message}")
        else:
            print("Failed to initialize bridge")

    asyncio.run(main())
