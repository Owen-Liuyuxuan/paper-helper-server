# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "google-generativeai>=0.8.0",
#     "requests>=2.31.0",
#     "beautifulsoup4>=4.12.0",
#     "markdownify>=0.13.0",
# ]
# ///
"""
Paper Helper AI - Comment Processing Script
This script:
1. Fetches the page content from the provided URL
2. Extracts the main text content
3. Sends the question + context to Gemini
4. Saves the response to response.md
"""
import os
import re
import sys
import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md
import google.generativeai as genai

def fetch_page_content(url: str) -> str:
    """Fetch and extract main content from a webpage."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; PaperHelperBot/1.0)"
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Remove script and style elements
        for element in soup(["script", "style", "nav", "header", "footer"]):
            element.decompose()
            
        # Try to find main content area
        main_content = (
            soup.find("main") or 
            soup.find("article") or 
            soup.find(class_=re.compile(r"content|article|post", re.I)) or
            soup.find("div", class_=re.compile(r"md-content", re.I)) or
            soup.body
        )
        
        if main_content:
            # Convert to markdown for better context
            content = md(str(main_content), heading_style="ATX")
            # Clean up excessive whitespace
            content = re.sub(r' {3,}', ' ', content)
            return content.strip()
        return "Could not extract page content."
    except requests.RequestException as e:
        return f"Error fetching page: {str(e)}"

def extract_question(comment_body: str) -> str:
    """Extract the actual question from the comment, removing the trigger."""
    # Remove @paper-helper trigger
    question = re.sub(r'@paper-helper\s*', '', comment_body, flags=re.IGNORECASE)
    return question.strip()

def generate_response(page_content: str, question: str) -> str:
    """Generate AI response using Gemini."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return "Error: GEMINI_API_KEY not configured."
        
    genai.configure(api_key=api_key)
    # Use Gemini 2.0 Flash for speed and cost efficiency
    model = genai.GenerativeModel("gemini-2.0-flash")
    
    # Truncate content if too long (Gemini has context limits)
    max_content_length = 30000
    if len(page_content) > max_content_length:
        page_content = page_content[:max_content_length] + " [Content truncated due to length...]"
        
    prompt = f"""You are Paper Helper, an AI assistant that helps readers understand academic papers and technical content. You are answering a question about the following page content:

---
{page_content}
---

User's Question: {question}

Instructions:
1. Answer the question based on the page content provided
2. Be concise but thorough
3. If the answer is not in the content, say so clearly
4. Use markdown formatting for readability
5. If referencing specific parts, quote them briefly
6. Keep your response under 1000 words

Please provide your response:"""

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error generating response: {str(e)}"

def main():
    # Get environment variables
    page_url = os.environ.get("PAGE_URL", "")
    comment_body = os.environ.get("COMMENT_BODY", "")
    commenter = os.environ.get("COMMENTER", "unknown")
    
    if not page_url or not comment_body:
        error_msg = "Missing required environment variables (PAGE_URL or COMMENT_BODY)"
        print(error_msg, file=sys.stderr)
        with open("response.md", "w") as f:
            f.write(error_msg)
        sys.exit(1)
        
    print(f"Processing question from {commenter}")
    print(f"Page URL: {page_url}")
    
    # Extract question
    question = extract_question(comment_body)
    print(f"Question: {question}")
    
    # Fetch page content
    print("Fetching page content...")
    page_content = fetch_page_content(page_url)
    print(f"Fetched {len(page_content)} characters of content")
    
    # Generate response
    print("Generating AI response...")
    response = generate_response(page_content, question)
    
    # Save response
    with open("response.md", "w") as f:
        f.write(response)
    print("Response saved to response.md")

if __name__ == "__main__":
    main()
