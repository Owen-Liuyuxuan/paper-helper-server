import os
import sys

# Add the project root to sys.path to allow 'src' imports
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.agent.researcher import Researcher

def main():
    # Load inputs from environment (populated by GitHub Action)
    page_url = os.environ.get("PAGE_URL", "")
    comment_body = os.environ.get("COMMENT_BODY", "")
    commenter = os.environ.get("COMMENTER", "unknown")

    if not page_url or not comment_body:
        print("Error: Missing PAGE_URL or COMMENT_BODY environment variables.", file=sys.stderr)
        sys.exit(1)

    print(f"Processing request for {commenter} on {page_url}...")
    
    # Initialize and run agent
    researcher = Researcher()
    answer = researcher.answer_question(page_url, comment_body)

    # Write output for GitHub Action to read
    with open("response.md", "w", encoding="utf-8") as f:
        f.write(answer)
    
    print("Done. Response written to response.md")

if __name__ == "__main__":
    main()
