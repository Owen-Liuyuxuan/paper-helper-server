import os
import sys
import re
from urllib.parse import urlparse

# Add the project root to sys.path to allow 'src' imports
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.agent.researcher import Researcher

def sanitize_input(text: str, max_length: int = 10000) -> str:
    """Sanitize input text by removing control characters and limiting length."""
    if not text:
        return ""
    
    # Remove null bytes and control characters except newlines and tabs
    sanitized = re.sub(r'[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F]', '', text)
    
    # Limit length
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized

def validate_url(url: str) -> bool:
    """Validate URL format and protocol."""
    try:
        parsed = urlparse(url)
        return parsed.scheme == 'https' and bool(parsed.netloc)
    except Exception:
        return False

def write_response(content: str, filename: str = "response.md") -> None:
    """Safely write response to file."""
    try:
        # Ensure content is not empty
        if not content or not content.strip():
            content = "Sorry, no response was generated. Please try again."
        
        # Limit response length
        max_length = 99999
        if len(content) > max_length:
            content = content[:max_length] + "\n\n[Response truncated due to length]"
        
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        
        print(f"✓ Response written to {filename}")
    except Exception as e:
        print(f"✗ Error writing response: {e}", file=sys.stderr)
        # Try to write error message
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write("Sorry, an error occurred while saving the response.")
        except:
            pass

def main():
    """Main entry point with comprehensive error handling."""
    print("=== Paper Helper AI Processing ===")
    
    # Load and validate inputs from environment
    page_url = os.environ.get("PAGE_URL", "").strip()
    comment_body = os.environ.get("COMMENT_BODY", "").strip()
    commenter = os.environ.get("COMMENTER", "unknown").strip()
    
    print(f"Commenter: {commenter}")
    print(f"Page URL: {page_url}")
    print(f"Comment length: {len(comment_body)} characters")
    
    # Validate required inputs
    if not page_url:
        error_msg = "Error: Missing PAGE_URL environment variable."
        print(error_msg, file=sys.stderr)
        write_response("Sorry, the page URL was not provided. Please try again.")
        sys.exit(1)
    
    if not comment_body:
        error_msg = "Error: Missing COMMENT_BODY environment variable."
        print(error_msg, file=sys.stderr)
        write_response("Sorry, your comment was empty. Please provide a question.")
        sys.exit(1)
    
    # Validate URL format
    if not validate_url(page_url):
        error_msg = f"Error: Invalid URL format: {page_url}"
        print(error_msg, file=sys.stderr)
        write_response("Sorry, the provided URL is invalid. Please contact the administrator.")
        sys.exit(1)
    
    # Sanitize inputs
    print("Sanitizing inputs...")
    sanitized_url = sanitize_input(page_url, max_length=2048)
    sanitized_comment = sanitize_input(comment_body, max_length=10000)
    
    if not sanitized_comment:
        error_msg = "Error: Comment body became empty after sanitization."
        print(error_msg, file=sys.stderr)
        write_response("Sorry, your comment could not be processed. Please try again.")
        sys.exit(1)
    
    print(f"Processing request for {commenter}...")
    print(f"Sanitized comment length: {len(sanitized_comment)} characters")
    
    # Initialize and run agent with error handling
    try:
        print("Initializing researcher...")
        researcher = Researcher()
        
        print("Generating answer...")
        answer = researcher.answer_question(sanitized_url, sanitized_comment)
        
        # Validate answer
        if not answer or not answer.strip():
            print("Warning: Empty answer received", file=sys.stderr)
            answer = "Sorry, I was unable to generate a response. Please try rephrasing your question."
        
        # Write response
        write_response(answer)
        
        print("✓ Processing complete")
        sys.exit(0)
        
    except KeyboardInterrupt:
        print("\n✗ Processing interrupted", file=sys.stderr)
        write_response("Sorry, processing was interrupted. Please try again.")
        sys.exit(1)
        
    except TimeoutError as e:
        error_msg = f"✗ Timeout error: {e}"
        print(error_msg, file=sys.stderr)
        write_response("Sorry, the request timed out. The page might be too large or the service is busy. Please try again later.")
        sys.exit(1)
        
    except ConnectionError as e:
        error_msg = f"✗ Connection error: {e}"
        print(error_msg, file=sys.stderr)
        write_response("Sorry, there was a connection error. Please try again later.")
        sys.exit(1)
        
    except ValueError as e:
        error_msg = f"✗ Validation error: {e}"
        print(error_msg, file=sys.stderr)
        write_response(f"Sorry, there was an issue with the input: {str(e)}")
        sys.exit(1)
        
    except Exception as e:
        error_msg = f"✗ Unexpected error: {type(e).__name__}: {e}"
        print(error_msg, file=sys.stderr)
        
        # Don't expose internal errors to users
        write_response("Sorry, an unexpected error occurred while processing your request. Please try again later.")
        sys.exit(1)

if __name__ == "__main__":
    main()
