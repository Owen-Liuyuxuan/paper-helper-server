from src.tools.scraper import Scraper

def test_scraper_cleaning():
    scraper = Scraper()
    html = """
    <html>
        <body>
            <nav>Menu</nav>
            <main class="md-content">
                <h1>DSGN: Deep Stereo Geometry Network</h1>
                <p>This is a summary of the paper.</p>
            </main>
            <footer>Footer Info</footer>
        </body>
    </html>
    """
    cleaned = scraper.clean_html(html)
    assert "# DSGN: Deep Stereo Geometry Network" in cleaned
    assert "Menu" not in cleaned
    assert "Footer Info" not in cleaned

def test_page_type_detection():
    scraper = Scraper()
    report_content = "Executive Summary\nTable of Contents\nPaper 1..."
    summary_content = "# DSGN\nPipeline details..."
    
    assert scraper.detect_page_type(report_content) == "daily_report"
    assert scraper.detect_page_type(summary_content) == "paper_summary"
