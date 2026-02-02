import re
import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md
from src.config import config
from loguru import logger
from typing import List, Optional

class Scraper:
    def __init__(self):
        self.headers = {"User-Agent": config.user_agent}

    def fetch_page(self, url: str) -> str:
        logger.info(f"Fetching page: {url}")
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            content = self.clean_html(response.text)
            logger.debug(f"Fetched and cleaned {len(content)} characters")
            return content
        except Exception as e:
            logger.error(f"Failed to fetch page: {e}")
            return f"Error fetching page: {str(e)}"

    def clean_html(self, html_content: str) -> str:
        soup = BeautifulSoup(html_content, "html.parser")
        
        for element in soup(["script", "style", "nav", "header", "footer", "aside"]):
            element.decompose()
            
        main_content = (
            soup.find(attrs={"role": "main"}) or
            soup.find("main") or 
            soup.find("article") or 
            soup.find(class_=re.compile(r"content|article|post|md-content", re.I)) or
            soup.body
        )
        
        if not main_content:
            logger.warning("Main content area not found in HTML")
            return "Could not identify main content area."

        # Remove localized sidebars
        for side in main_content.find_all(class_=re.compile(r"bs-sidebar|well", re.I)):
            side.decompose()

        return md(str(main_content), heading_style="ATX").strip()

    def extract_pdf_links(self, url: str) -> List[str]:
        """Extract potential PDF links from the page."""
        logger.info(f"Extracting PDF links from: {url}")
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")
            links = []
            for a in soup.find_all('a', href=True):
                href = a['href']
                if href.endswith('.pdf') or 'arxiv.org/pdf' in href:
                    # Handle relative URLs
                    if not href.startswith('http'):
                        from urllib.parse import urljoin
                        href = urljoin(url, href)
                    links.append(href)
            
            logger.info(f"Found {len(links)} PDF links: {links}")
            return list(set(links)) # Unique links
        except Exception as e:
            logger.error(f"Error extracting PDF links: {e}")
            return []

    @staticmethod
    def detect_page_type(content: str) -> str:
        if "Executive Summary" in content or "Table of Contents" in content:
            page_type = "daily_report"
        else:
            page_type = "paper_summary"
        logger.info(f"Detected page type: {page_type}")
        return page_type
