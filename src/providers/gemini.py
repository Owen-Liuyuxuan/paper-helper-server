from google import genai
from google.genai import types
from src.config import config
from loguru import logger
from typing import List, Union, Optional


class GeminiProvider:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or config.api_key
        if not self.api_key:
            logger.error("No API key found for GeminiProvider")
            raise ValueError("API Key is required")
            
        self.client = genai.Client(api_key=self.api_key)
        self.model_name = config.model_name
        logger.info(f"Initialized GeminiProvider with model: {self.model_name}")

    def generate(self, prompt: str, pdf_data: Optional[bytes] = None) -> str:
        """Generates content with optional PDF support."""
        contents = []
        
        if pdf_data:
            logger.info("Including PDF data in Gemini request")
            contents.append(
                types.Part.from_bytes(
                    data=pdf_data,
                    mime_type="application/pdf"
                )
            )
        
        contents.append(prompt)
        
        try:
            logger.info("Calling Gemini API...")
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    temperature=0.2,
                    thinking_config=types.ThinkingConfig(thinking_budget=0)
                )
            )
            logger.debug("Gemini response received")
            return response.text
        except Exception as e:
            logger.error(f"Gemini generation failed: {e}")
            return f"Error: {str(e)}"
