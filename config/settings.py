"""OmniControl configuration."""

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings
from pathlib import Path
from typing import Literal, Optional


class VisionConfig(BaseModel):
    """Vision model configuration."""
    provider: Literal["ollama", "openai", "anthropic", "google"] = "ollama"
    model: str = "llava:latest"
    ollama_base_url: str = "http://localhost:11434"
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o"
    anthropic_api_key: Optional[str] = None
    anthropic_model: str = "claude-3-5-sonnet-20241022"
    google_api_key: Optional[str] = None
    google_model: str = "gemini-1.5-pro"
    max_retries: int = 3
    timeout: int = 60
    
    from pydantic import model_validator
    
    @model_validator(mode='after')
    def validate_api_keys(self):
        """Validate that required API keys are present for the selected provider."""
        if self.provider == "openai" and not self.openai_api_key:
            raise ValueError("OpenAI provider requires openai_api_key to be set")
        if self.provider == "anthropic" and not self.anthropic_api_key:
            raise ValueError("Anthropic provider requires anthropic_api_key to be set")
        if self.provider == "google" and not self.google_api_key:
            raise ValueError("Google provider requires google_api_key to be set")
        return self


class OCRConfig(BaseModel):
    """OCR configuration."""
    provider: Literal["easyocr", "tesseract"] = "easyocr"
    languages: list[str] = ["en"]
    use_gpu: bool = False
    confidence_threshold: float = 0.6


class VoiceConfig(BaseModel):
    """Voice input/output configuration."""
    whisper_model: str = "base"
    whisper_device: str = "auto"
    whisper_compute_type: str = "int8"
    tts_provider: Literal["pyttsx3", "coqui", "elevenlabs"] = "pyttsx3"
    elevenlabs_api_key: Optional[str] = None
    elevenlabs_voice: str = "Rachel"
    input_device_index: Optional[int] = None
    silence_threshold: float = 0.01
    min_silence_duration: float = 1.0


class AgentConfig(BaseModel):
    """Agent behavior configuration."""
    max_steps: int = 20
    temperature: float = 0.3
    planning_model: Optional[str] = None  # Uses vision model if not set
    execution_model: Optional[str] = None
    memory_enabled: bool = True
    require_confirmation_destructive: bool = True
    require_confirmation_execution: bool = True
    require_confirmation_navigation: bool = False
    log_all_actions: bool = True


class MemoryConfig(BaseModel):
    """Memory/vector DB configuration."""
    enabled: bool = True
    persist_directory: str = "./data/memory"
    collection_name: str = "omnicontrol_actions"
    embedding_model: str = "all-MiniLM-L6-v2"
    max_short_term_items: int = 50


class SecurityConfig(BaseModel):
    """Security configuration."""
    supervised_mode: bool = True
    require_confirmation_for: list[str] = Field(default_factory=lambda: [
        "delete", "execute", "install", "download", "navigate",
        "send_keys", "click", "type_text"
    ])
    dangerous_commands: list[str] = Field(default_factory=lambda: [
        "rm -rf", "del /f", "format", "shutdown", "restart",
        "sudo", "apt-get", "pip install", "npm install"
    ])
    max_consecutive_destructive: int = 1
    block_sites: list[str] = Field(default_factory=list)


class UIConfig(BaseModel):
    """UI configuration."""
    theme: str = "dark"
    color_theme: str = "blue"
    window_width: int = 900
    window_height: int = 700
    show_screenshot_preview: bool = True
    font_size: int = 13


class GlobalHotkeyConfig(BaseModel):
    """Global hotkey configuration."""
    toggle_agent: str = "ctrl+alt+space"
    emergency_stop: str = "ctrl+alt+escape"
    capture_screen: str = "ctrl+alt+s"
    voice_input: str = "ctrl+alt+v"


class OmniConfig(BaseSettings):
    """Main configuration for OmniControl."""
    app_name: str = "OmniControl"
    version: str = "0.1.0"
    platform: str = "auto"  # auto, windows, linux, macos
    
    # Sub-configs
    vision: VisionConfig = Field(default_factory=VisionConfig)
    ocr: OCRConfig = Field(default_factory=OCRConfig)
    voice: VoiceConfig = Field(default_factory=VoiceConfig)
    agent: AgentConfig = Field(default_factory=AgentConfig)
    memory: MemoryConfig = Field(default_factory=MemoryConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    ui: UIConfig = Field(default_factory=UIConfig)
    hotkeys: GlobalHotkeyConfig = Field(default_factory=GlobalHotkeyConfig)
    
    # Paths
    data_dir: Path = Path("./data")
    log_dir: Path = Path("./logs")
    screenshots_dir: Path = Path("./data/screenshots")
    
    # Screen capture
    screenshot_interval: float = 2.0
    screenshot_quality: int = 85
    screenshot_max_size: tuple[int, int] = (1920, 1080)
    
    class Config:
        env_prefix = "OMNI_"
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global config instance
config = OmniConfig()
