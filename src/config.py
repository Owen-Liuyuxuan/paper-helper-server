import os
import sys
from loguru import logger

# Configure Loguru
logger.remove()
logger.add(sys.stderr, format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>")

from pydantic import BaseModel

class Config(BaseModel):
    gemini_api_key: str = os.environ.get("GEMINI_API_KEY", "")
    google_api_key: str = os.environ.get("GOOGLE_API_KEY", "") # Support both env names
    model_name: str = "gemini-2.5-flash-lite"
    max_content_characters: int = 30000
    user_agent: str = "Mozilla/5.0 (compatible; PaperHelperBot/1.0)"

    @property
    def api_key(self) -> str:
        return self.gemini_api_key or self.google_api_key

config = Config()
