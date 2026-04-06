"""Vision analysis module - Screen understanding with multiple LLM providers.

Supports:
- Ollama (local, preferred) - LLaVA, Florence-2
- OpenAI API - GPT-4o
- Anthropic API - Claude 3.5 Sonnet
- Google API - Gemini 1.5 Pro
"""

from __future__ import annotations

import json
from typing import Optional
from PIL import Image
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential

from config.settings import config


class VisionAnalyzer:
    """Analyzes screenshots using multimodal LLMs.
    
    Provides unified interface for screen understanding regardless of backend.
    """
    
    def __init__(self):
        self._log = logger.bind(component="vision")
        self._client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize the appropriate vision client."""
        provider = config.vision.provider
        self._log.info(f"Initializing vision provider: {provider}")
        
        if provider == "ollama":
            self._init_ollama()
        elif provider == "openai":
            self._init_openai()
        elif provider == "anthropic":
            self._init_anthropic()
        elif provider == "google":
            self._init_google()
        else:
            raise ValueError(f"Unknown vision provider: {provider}")
    
    def _init_ollama(self):
        """Initialize Ollama client for local vision."""
        try:
            from langchain_ollama import ChatOllama
            self._client = ChatOllama(
                model=config.vision.model,
                base_url=config.vision.ollama_base_url,
                temperature=config.agent.temperature,
            )
            self._log.info(f"Ollama client initialized: {config.vision.model}")
        except ImportError:
            self._log.error("langchain-ollama not installed")
            raise
    
    def _init_openai(self):
        """Initialize OpenAI client."""
        try:
            from langchain_openai import ChatOpenAI
            self._client = ChatOpenAI(
                model=config.vision.openai_model,
                api_key=config.vision.openai_api_key,
                temperature=config.agent.temperature,
            )
            self._log.info(f"OpenAI client initialized: {config.vision.openai_model}")
        except ImportError:
            self._log.error("langchain-openai not installed")
            raise
    
    def _init_anthropic(self):
        """Initialize Anthropic client."""
        try:
            from langchain_anthropic import ChatAnthropic
            self._client = ChatAnthropic(
                model=config.vision.anthropic_model,
                api_key=config.vision.anthropic_api_key,
                temperature=config.agent.temperature,
            )
            self._log.info(f"Anthropic client initialized: {config.vision.anthropic_model}")
        except ImportError:
            self._log.error("langchain-anthropic not installed")
            raise
    
    def _init_google(self):
        """Initialize Google Gemini client."""
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            self._client = ChatGoogleGenerativeAI(
                model=config.vision.google_model,
                api_key=config.vision.google_api_key,
                temperature=config.agent.temperature,
            )
            self._log.info(f"Google client initialized: {config.vision.google_model}")
        except ImportError:
            self._log.error("langchain-google-genai not installed")
            raise
    
    @retry(
        stop=stop_after_attempt(config.vision.max_retries),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        reraise=True,
    )
    async def analyze_screen(
        self,
        image: Image.Image,
        prompt: str,
        system_prompt: Optional[str] = None
    ) -> str:
        """Analyze a screenshot with the given prompt.
        
        Args:
            image: PIL Image of the screenshot
            prompt: User prompt/question about the image
            system_prompt: Optional system prompt
            
        Returns:
            LLM response as string
        """
        if not self._client:
            raise RuntimeError("Vision client not initialized")
        
        from langchain_core.messages import HumanMessage
        
        # Prepare messages
        messages = []
        
        if system_prompt:
            from langchain_core.messages import SystemMessage
            messages.append(SystemMessage(content=system_prompt))
        
        # Create multimodal message
        # Different providers handle images differently
        if config.vision.provider == "ollama":
            # Ollama accepts images directly in some models
            messages.append(HumanMessage(content=[
                {"type": "image", "image": image},
                {"type": "text", "text": prompt},
            ]))
        elif config.vision.provider == "openai":
            # OpenAI requires base64 encoding
            from core.screen_capture import ScreenCapture
            img_base64 = ScreenCapture.image_to_base64(image)
            messages.append(HumanMessage(content=[
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/png;base64,{img_base64}",
                        "detail": "high"
                    }
                },
                {"type": "text", "text": prompt},
            ]))
        elif config.vision.provider == "anthropic":
            # Anthropic requires base64
            from core.screen_capture import ScreenCapture
            img_base64 = ScreenCapture.image_to_base64(image)
            messages.append(HumanMessage(content=[
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/png",
                        "data": img_base64,
                    }
                },
                {"type": "text", "text": prompt},
            ]))
        elif config.vision.provider == "google":
            # Google Gemini
            messages.append(HumanMessage(content=[
                image,
                prompt,
            ]))
        
        # Invoke the model
        response = await self._client.ainvoke(messages)
        
        self._log.debug(f"Vision response length: {len(response.content)}")
        return str(response.content)
    
    async def describe_screen(self, image: Image.Image) -> str:
        """Get a detailed description of what's on screen."""
        prompt = """Analyze this screenshot in detail. Describe:
1. What application(s) are visible
2. Key UI elements (buttons, menus, text fields, dialogs)
3. Any visible text content
4. The current state/focus of the application
5. Any error messages or notifications

Be specific about positions and appearances."""
        
        return await self.analyze_screen(image, prompt)
    
    async def find_element(
        self,
        image: Image.Image,
        element_description: str
    ) -> dict:
        """Find a specific UI element on screen.
        
        Returns dict with estimated coordinates and confidence.
        """
        prompt = f"""Find the following UI element on this screen: {element_description}

Return ONLY a JSON object with:
- "found": boolean indicating if found
- "x": estimated center X coordinate (0-1920)
- "y": estimated center Y coordinate (0-1080)
- "width": estimated width
- "height": estimated height
- "confidence": confidence score 0-1
- "description": brief description of what you see

If not found, set "found" to false and other fields to null."""
        
        response = await self.analyze_screen(image, prompt)
        
        try:
            # Try to extract JSON from response
            if "{" in response:
                json_start = response.index("{")
                json_end = response.rindex("}") + 1
                json_str = response[json_start:json_end]
                return json.loads(json_str)
        except (json.JSONDecodeError, ValueError) as e:
            self._log.warning(f"Failed to parse element finding response: {e}")
        
        return {
            "found": False,
            "x": None,
            "y": None,
            "width": None,
            "height": None,
            "confidence": 0,
            "description": response,
        }
    
    async def plan_next_action(
        self,
        image: Image.Image,
        goal: str,
        current_step: int = 0,
        previous_actions: list[str] = None
    ) -> dict:
        """Ask the LLM to plan the next action based on screen state.
        
        Returns a structured action plan.
        """
        prev_actions_str = "\n".join(previous_actions) if previous_actions else "None"
        
        prompt = f"""You are controlling a computer to achieve this goal: {goal}

Current step: {current_step}
Previous actions taken:
{prev_actions_str}

Analyze the current screen and determine the NEXT action to take.
Return ONLY a JSON object with:
- "action": one of [click, type_text, hotkey, scroll, wait, screenshot, done]
- "description": human-readable description of what to do
- "parameters": action-specific parameters
  - For click: {"x": number, "y": number, "button": "left"|"right"}
  - For type_text: {"text": "string"}
  - For hotkey: {"keys": ["key1", "key2"]}
  - For scroll: {"direction": "up"|"down"|"left"|"right", "amount": number}
  - For wait: {"duration": seconds}
  - For screenshot: {{}}
  - For done: {"result": "final result description"}
- "reasoning": why this action is needed
- "confidence": confidence in this action (0-1)
- "is_destructive": boolean - will this delete or modify data?

Be precise with coordinates if clicking. Think step by step."""
        
        response = await self.analyze_screen(image, prompt)
        
        try:
            if "{" in response:
                json_start = response.index("{")
                json_end = response.rindex("}") + 1
                json_str = response[json_start:json_end]
                return json.loads(json_str)
        except (json.JSONDecodeError, ValueError) as e:
            self._log.warning(f"Failed to parse planning response: {e}")
        
        # Fallback
        return {
            "action": "screenshot",
            "description": "Take another screenshot to reassess",
            "parameters": {},
            "reasoning": f"Could not parse planning response: {response[:200]}",
            "confidence": 0.3,
            "is_destructive": False,
        }


# Global vision analyzer instance
vision_analyzer = VisionAnalyzer()
