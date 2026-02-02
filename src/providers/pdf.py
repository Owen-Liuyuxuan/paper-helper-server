import requests
from loguru import logger
from src.config import config
from typing import Optional

class PDFProvider:
    def __init__(self):
        self.headers = {"User-Agent": config.user_agent}

    def download_pdf(self, url: str) -> Optional[bytes]:
        """Downloads PDF and returns bytes."""
        logger.info(f"Downloading PDF from: {url}")
        try:
            # Arxiv usually requires standard user agent or it might block
            response = requests.get(url, headers=self.headers, timeout=60)
            response.raise_for_status()
            
            # Check if it's actually a PDF
            content_type = response.headers.get('Content-Type', '').lower()
            if 'application/pdf' not in content_type and not url.endswith('.pdf'):
                logger.warning(f"URL might not be a PDF. Content-Type: {content_type}")
            
            data = response.content
            logger.info(f"Successfully downloaded PDF ({len(data)} bytes)")
            return data
        except Exception as e:
            logger.error(f"Failed to download PDF: {e}")
            return None
