from src.agent.prompts import SYSTEM_PROMPT, USER_QUESTION_TEMPLATE
from src.tools.scraper import Scraper
from src.providers.pdf import PDFProvider
from src.providers.gemini import GeminiProvider
from src.config import config
from loguru import logger
import json

class Researcher:
    def __init__(self, api_key: str = None):
        self.scraper = Scraper()
        self.pdf_provider = PDFProvider()
        self.gemini = GeminiProvider(api_key=api_key)

    def answer_question(self, url: str, question: str) -> str:
        # 1. Page Analysis & Scrape
        logger.info(f"Starting analysis for: {url}")
        content = self.scraper.fetch_page(url)
        page_type = self.scraper.detect_page_type(content)
        
        # 2. PDF Identification
        pdf_links = self.scraper.extract_pdf_links(url)
        pdf_data = None
        
        # 3. Handle Multi-paper vs Single-paper
        if page_type == "daily_report":
            logger.info("Handling daily report logic")
            # In a daily report, we might have multiple PDFs. 
            # First, ask Gemini which paper is relevant.
            target_info = self._identify_relevant_paper(content, question, pdf_links)
            if target_info and target_info.get("pdf_url"):
                pdf_url = target_info["pdf_url"]
                logger.info(f"Identified relevant PDF: {pdf_url}")
                pdf_data = self.pdf_provider.download_pdf(pdf_url)
        else:
            # Single paper
            if pdf_links:
                pdf_url = pdf_links[0]
                logger.info(f"Single paper mode. Attempting PDF download: {pdf_url}")
                pdf_data = self.pdf_provider.download_pdf(pdf_url)

        # 4. Generate Final Answer
        logger.info("Preparing final prompt...")
        system_msg = SYSTEM_PROMPT.format(page_type=page_type, page_content=content)
        user_msg = USER_QUESTION_TEMPLATE.format(question=question)
        
        full_prompt = f"{system_msg}\n\n{user_msg}"
        
        return self.gemini.generate(full_prompt, pdf_data=pdf_data)

    def _identify_relevant_paper(self, context: str, question: str, pdf_links: list) -> dict:
        """Helper to identify the specific paper in a list."""
        logger.info("Asking Gemini to identify the relevant paper from the list...")
        
        identify_prompt = f"""Given the following list of papers and a user question, identify which paper (title and its PDF URL) is most relevant.
        
        PAPERS:
        {context[:10000]}
        
        PDF LINKS FOUND ON PAGE:
        {pdf_links}
        
        QUESTION:
        {question}
        
        Return ONLY a JSON object with keys 'title' and 'pdf_url'. If none are relevant, return null."""
        
        try:
            response = self.gemini.generate(identify_prompt)
            # Clean response for JSON parsing (remove markdown code blocks if any)
            clean_json = response.strip().replace("```json", "").replace("```", "").strip()
            return json.loads(clean_json)
        except Exception as e:
            logger.warning(f"Failed to identify specific paper: {e}")
            return None
