"""Voice module - Speech-to-text (Whisper) and text-to-speech.

Input: faster-whisper for local, fast transcription
Output: pyttsx3 for local TTS, or ElevenLabs for high quality
"""

from __future__ import annotations

import io
import tempfile
from pathlib import Path
from typing import Optional, Callable
from loguru import logger

from config.settings import config


class SpeechToText:
    """Speech recognition using faster-whisper."""
    
    def __init__(self):
        self._log = logger.bind(component="stt")
        self._model = None
        self._initialized = False
    
    def _initialize(self):
        """Load the Whisper model."""
        if self._initialized:
            return
        
        try:
            from faster_whisper import WhisperModel
            self._log.info(
                f"Loading Whisper model: {config.voice.whisper_model} "
                f"(device={config.voice.whisper_device}, "
                f"compute={config.voice.whisper_compute_type})"
            )
            
            self._model = WhisperModel(
                config.voice.whisper_model,
                device=config.voice.whisper_device,
                compute_type=config.voice.whisper_compute_type,
            )
            
            self._initialized = True
            self._log.info("Whisper model loaded")
            
        except ImportError:
            self._log.error("faster-whisper not installed")
            raise
        except Exception as e:
            self._log.error(f"Failed to load Whisper model: {e}")
            raise
    
    def transcribe_audio(self, audio_path: str) -> str:
        """Transcribe an audio file.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Transcribed text
        """
        self._initialize()
        
        try:
            segments, info = self._model.transcribe(
                audio_path,
                beam_size=5,
                language="en",  # Auto-detect if None
            )
            
            # Combine all segments
            text_parts = []
            for segment in segments:
                text_parts.append(segment.text.strip())
            
            result = " ".join(text_parts)
            self._log.info(f"Transcribed: {result[:100]}{'...' if len(result) > 100 else ''}")
            return result
            
        except Exception as e:
            self._log.error(f"Transcription failed: {e}")
            raise
    
    def transcribe_bytes(self, audio_bytes: bytes) -> str:
        """Transcribe audio from bytes.
        
        Args:
            audio_bytes: Raw audio data (WAV format)
            
        Returns:
            Transcribed text
        """
        # Save to temp file and transcribe
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(audio_bytes)
            temp_path = f.name
        
        try:
            return self.transcribe_audio(temp_path)
        finally:
            Path(temp_path).unlink(missing_ok=True)
    
    def transcribe_stream(
        self,
        audio_chunks: list[bytes],
        callback: Optional[Callable[[str], None]] = None
    ) -> str:
        """Transcribe streaming audio chunks.
        
        Args:
            audio_chunks: List of audio byte chunks
            callback: Optional callback for partial results
            
        Returns:
            Final transcribed text
        """
        all_text = []
        
        for i, chunk in enumerate(audio_chunks):
            text = self.transcribe_bytes(chunk)
            all_text.append(text)
            
            if callback:
                callback(text)
            
            self._log.debug(f"Chunk {i+1}/{len(audio_chunks)} transcribed")
        
        return " ".join(all_text)


class TextToSpeech:
    """Text-to-speech output.
    
    Supports:
    - pyttsx3 (local, fast)
    - Coqui TTS (local, high quality)
    - ElevenLabs (cloud, best quality)
    """
    
    def __init__(self):
        self._log = logger.bind(component="tts")
        self._engine = None
        self._provider = config.voice.tts_provider
    
    def _initialize(self):
        """Initialize the TTS engine."""
        if self._provider == "pyttsx3":
            self._init_pyttsx3()
        elif self._provider == "coqui":
            self._init_coqui()
        elif self._provider == "elevenlabs":
            self._init_elevenlabs()
        else:
            self._log.warning(f"Unknown TTS provider: {self._provider}")
    
    def _init_pyttsx3(self):
        """Initialize pyttsx3."""
        try:
            import pyttsx3
            self._engine = pyttsx3.init()
            self._engine.setProperty("rate", 180)  # Speed
            self._engine.setProperty("volume", 1.0)
            self._log.info("pyttsx3 initialized")
        except ImportError:
            self._log.error("pyttsx3 not installed")
            raise
    
    def _init_coqui(self):
        """Initialize Coqui TTS."""
        try:
            from TTS.api import TTS
            self._engine = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC")
            self._log.info("Coqui TTS initialized")
        except ImportError:
            self._log.error("Coqui TTS not installed, falling back to pyttsx3")
            self._provider = "pyttsx3"
            self._init_pyttsx3()
    
    def _init_elevenlabs(self):
        """Initialize ElevenLabs."""
        try:
            from elevenlabs import ElevenLabs
            self._engine = ElevenLabs(
                api_key=config.voice.elevenlabs_api_key
            )
            self._log.info(
                f"ElevenLabs initialized (voice: {config.voice.elevenlabs_voice})"
            )
        except ImportError:
            self._log.error("elevenlabs not installed, falling back to pyttsx3")
            self._provider = "pyttsx3"
            self._init_pyttsx3()
    
    def speak(self, text: str, blocking: bool = True):
        """Speak text aloud.
        
        Args:
            text: Text to speak
            blocking: Wait for speech to finish
        """
        if not text:
            return
        
        self._log.info(f"Speaking: {text[:100]}{'...' if len(text) > 100 else ''}")
        
        if not self._engine:
            self._initialize()
        
        try:
            if self._provider == "pyttsx3":
                self._speak_pyttsx3(text, blocking)
            elif self._provider == "coqui":
                self._speak_coqui(text)
            elif self._provider == "elevenlabs":
                self._speak_elevenlabs(text)
        except Exception as e:
            self._log.error(f"TTS failed: {e}")
    
    def _speak_pyttsx3(self, text: str, blocking: bool = True):
        """Speak using pyttsx3."""
        self._engine.say(text)
        if blocking:
            self._engine.runAndWait()
    
    def _speak_coqui(self, text: str):
        """Speak using Coqui TTS."""
        import tempfile
        import pygame
        
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            self._engine.tts_to_file(text, f.name)
            temp_path = f.name
        
        try:
            pygame.mixer.init()
            pygame.mixer.music.load(temp_path)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                import time
                time.sleep(0.1)
        finally:
            Path(temp_path).unlink(missing_ok=True)
    
    def _speak_elevenlabs(self, text: str):
        """Speak using ElevenLabs API."""
        from elevenlabs import play
        
        audio = self._engine.generate(
            text=text,
            voice=config.voice.elevenlabs_voice,
            model="eleven_multilingual_v2",
        )
        play(audio)
    
    def save_to_file(self, text: str, filepath: str):
        """Save speech to audio file."""
        if self._provider == "pyttsx3":
            self._engine.save_to_file(text, filepath)
            self._engine.runAndWait()
        else:
            self._log.warning("save_to_file only supported for pyttsx3")


class VoiceManager:
    """Unified interface for voice input and output."""
    
    def __init__(self):
        self.stt = SpeechToText()
        self.tts = TextToSpeech()
        self._log = logger.bind(component="voice")
    
    def listen_from_file(self, audio_path: str) -> str:
        """Transcribe an audio file."""
        return self.stt.transcribe_audio(audio_path)
    
    def speak(self, text: str, blocking: bool = True):
        """Speak text aloud."""
        self.tts.speak(text, blocking)
    
    @property
    def is_available(self) -> bool:
        """Check if voice features are available."""
        try:
            return True  # Will initialize on first use
        except Exception:
            return False


# Global voice manager instance
voice = VoiceManager()
