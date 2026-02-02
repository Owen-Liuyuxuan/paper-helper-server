from unittest.mock import MagicMock
import pytest
from src.agent.researcher import Researcher

def test_researcher_pdf_logic(mocker):
    # Mock Gemini
    mock_gemini = mocker.patch("src.agent.researcher.GeminiProvider")
    mock_gemini_inst = mock_gemini.return_value
    mock_gemini_inst.generate.return_value = "PDF Content Answer"
    
    # Mock Scraper
    mock_scraper = mocker.patch("src.agent.researcher.Scraper")
    mock_scraper_inst = mock_scraper.return_value
    mock_scraper_inst.fetch_page.return_value = "Paper Title..."
    mock_scraper_inst.detect_page_type.return_value = "paper_summary"
    mock_scraper_inst.extract_pdf_links.return_value = ["http://test.com/paper.pdf"]
    
    # Mock PDF Provider
    mock_pdf = mocker.patch("src.agent.researcher.PDFProvider")
    mock_pdf_inst = mock_pdf.return_value
    mock_pdf_inst.download_pdf.return_value = b"%PDF-1.4 mock data"
    
    researcher = Researcher(api_key="fake")
    answer = researcher.answer_question("http://test.com", "Explain the math")
    
    assert answer == "PDF Content Answer"
    # Verify PDF was downloaded
    mock_pdf_inst.download_pdf.assert_called_once_with("http://test.com/paper.pdf")
    # Verify Gemini was called with pdf_data
    _, kwargs = mock_gemini_inst.generate.call_args
    assert kwargs["pdf_data"] == b"%PDF-1.4 mock data"

def test_researcher_daily_report_identification(mocker):
    mock_gemini = mocker.patch("src.agent.researcher.GeminiProvider")
    mock_gemini_inst = mock_gemini.return_value
    
    # Mock sequence: 
    # 1. Identify paper (returns JSON)
    # 2. Final answer
    mock_gemini_inst.generate.side_effect = [
        '{"title": "Paper A", "pdf_url": "http://paper-a.pdf"}',
        "Final Answer about Paper A"
    ]
    
    mock_scraper = mocker.patch("src.agent.researcher.Scraper")
    mock_scraper_inst = mock_scraper.return_value
    mock_scraper_inst.detect_page_type.return_value = "daily_report"
    mock_scraper_inst.extract_pdf_links.return_value = ["http://paper-a.pdf", "http://paper-b.pdf"]
    
    mock_pdf = mocker.patch("src.agent.researcher.PDFProvider")
    
    researcher = Researcher(api_key="fake")
    answer = researcher.answer_question("http://daily.com", "Tell me about Paper A")
    
    assert answer == "Final Answer about Paper A"
    # Verify identification was called
    assert mock_gemini_inst.generate.call_count == 2
    # Verify PDF download was attempted for the correct URL
    mock_pdf.return_value.download_pdf.assert_called_once_with("http://paper-a.pdf")
