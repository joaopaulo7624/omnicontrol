"""OCR module for text extraction from screenshots.

Supports EasyOCR and Tesseract as fallback.
"""

from __future__ import annotations

from typing import Optional
from PIL import Image
import numpy as np
from loguru import logger

from config.settings import config


class OCREngine:
    """Optical Character Recognition for screenshots."""
    
    def __init__(self):
        self._log = logger.bind(component="ocr")
        self._reader = None
        self._initialize()
    
    def _initialize(self):
        """Initialize the OCR engine."""
        provider = config.ocr.provider
        
        if provider == "easyocr":
            self._init_easyocr()
        elif provider == "tesseract":
            self._init_tesseract()
        else:
            raise ValueError(f"Unknown OCR provider: {provider}")
    
    def _init_easyocr(self):
        """Initialize EasyOCR."""
        try:
            import easyocr
            self._reader = easyocr.Reader(
                config.ocr.languages,
                gpu=config.ocr.use_gpu,
                verbose=False,
            )
            self._log.info(
                f"EasyOCR initialized. Languages: {config.ocr.languages}, "
                f"GPU: {config.ocr.use_gpu}"
            )
        except ImportError:
            self._log.error("easyocr not installed, falling back to tesseract")
            config.ocr.provider = "tesseract"
            self._init_tesseract()
    
    def _init_tesseract(self):
        """Initialize Tesseract OCR."""
        try:
            import pytesseract
            # Verify tesseract is available
            pytesseract.get_tesseract_version()
            self._reader = pytesseract
            self._log.info("Tesseract OCR initialized")
        except ImportError:
            self._log.error("pytesseract not installed")
            raise
        except Exception as e:
            self._log.error(f"Tesseract not found: {e}")
            raise
    
    def extract_text(
        self,
        image: Image.Image,
        lang: Optional[str] = None
    ) -> str:
        """Extract all text from an image.
        
        Args:
            image: PIL Image to process
            lang: Optional language override
            
        Returns:
            Extracted text as string
        """
        if config.ocr.provider == "easyocr":
            return self._easyocr_extract(image, lang)
        else:
            return self._tesseract_extract(image, lang)
    
    def _easyocr_extract(
        self,
        image: Image.Image,
        lang: Optional[str] = None
    ) -> str:
        """Extract text using EasyOCR."""
        import easyocr
        
        # Convert to numpy
        img_array = np.array(image)
        
        languages = [lang] if lang else config.ocr.languages
        
        results = self._reader.readtext(
            img_array,
            detail=1,
            paragraph=True,
        )
        
        # Filter by confidence and extract text
        texts = []
        for bbox, text, confidence in results:
            if confidence >= config.ocr.confidence_threshold:
                texts.append(text)
        
        return " ".join(texts)
    
    def _tesseract_extract(
        self,
        image: Image.Image,
        lang: Optional[str] = None
    ) -> str:
        """Extract text using Tesseract."""
        import pytesseract
        
        lang_str = lang or "+".join(config.ocr.languages)
        
        custom_config = (
            f"--oem 3 --psm 6 -l {lang_str}"
        )
        
        text = pytesseract.image_to_string(
            image,
            config=custom_config,
        )
        
        return text.strip()
    
    def extract_text_with_positions(
        self,
        image: Image.Image
    ) -> list[dict]:
        """Extract text with bounding box positions.
        
        Returns list of dicts with text, bbox, and confidence.
        """
        if config.ocr.provider == "easyocr":
            return self._easyocr_with_positions(image)
        else:
            return self._tesseract_with_positions(image)
    
    def _easyocr_with_positions(self, image: Image.Image) -> list[dict]:
        """Extract text with positions using EasyOCR."""
        img_array = np.array(image)
        
        results = self._reader.readtext(
            img_array,
            detail=1,
            paragraph=False,
        )
        
        texts = []
        for bbox, text, confidence in results:
            if confidence >= config.ocr.confidence_threshold:
                # bbox is list of 4 points [[x1,y1],[x2,y2],[x3,y3],[x4,y4]]
                x_coords = [point[0] for point in bbox]
                y_coords = [point[1] for point in bbox]
                
                texts.append({
                    "text": text,
                    "confidence": confidence,
                    "bbox": {
                        "x_min": min(x_coords),
                        "y_min": min(y_coords),
                        "x_max": max(x_coords),
                        "y_max": max(y_coords),
                        "points": bbox,
                    }
                })
        
        # Sort by y position (top to bottom), then x
        texts.sort(key=lambda t: (t["bbox"]["y_min"], t["bbox"]["x_min"]))
        
        return texts
    
    def _tesseract_with_positions(self, image: Image.Image) -> list[dict]:
        """Extract text with positions using Tesseract."""
        import pytesseract
        
        data = pytesseract.image_to_data(
            image,
            output_type=pytesseract.Output.DICT,
            config=f"--oem 3 --psm 6 -l {'+'.join(config.ocr.languages)}"
        )
        
        texts = []
        for i in range(len(data["text"])):
            text = data["text"][i].strip()
            conf = int(data["conf"][i])
            
            if text and conf >= int(config.ocr.confidence_threshold * 100):
                texts.append({
                    "text": text,
                    "confidence": conf / 100.0,
                    "bbox": {
                        "x_min": data["left"][i],
                        "y_min": data["top"][i],
                        "x_max": data["left"][i] + data["width"][i],
                        "y_max": data["top"][i] + data["height"][i],
                    }
                })
        
        return texts
    
    def find_text_on_screen(
        self,
        image: Image.Image,
        search_text: str
    ) -> Optional[dict]:
        """Find specific text on the screen.
        
        Returns position info if found, None otherwise.
        """
        texts = self.extract_text_with_positions(image)
        
        search_lower = search_text.lower()
        
        for item in texts:
            if search_lower in item["text"].lower():
                self._log.debug(
                    f"Found text '{item['text']}' "
                    f"at ({item['bbox']['x_min']}, {item['bbox']['y_min']})"
                )
                return item
        
        return None


# Global OCR instance
ocr_engine = OCREngine()
