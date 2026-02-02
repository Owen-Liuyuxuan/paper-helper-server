# Paper Helper Server

AI-powered Q&A server for [papers_reading_sharing.github.io](https://owen-liuyuxuan.github.io/papers_reading_sharing.github.io/).

## Overview

This repository serves as the backend for the Paper Helper comment bot. When users comment `@paper-helper <question>` on utterances issues, this server:

1.  Validates the user against an allowlist
2.  Fetches the page content
3.  Processes the question with Google Gemini
4.  Posts the response back to the issue

## Architecture

```
Client Repo (papers_reading_sharing.github.io)
│
├── User comments @paper-helper
│   └── Triggers workflow_dispatch ──────────────────┐
│                                                    ▼
│                                      ┌─────────────────────────────┐
│                                      │      This Repo (Server)     │
│                                      │                             │
│                                      │  1. Check allowlist         │
│                                      │  2. Fetch page content      │
│                                      │  3. Call Gemini API         │
│                                      │  4. Post response           │
│                                      └─────────────────────────────┘
```

## Setup

### Required Secrets

Configure these in repository Settings > Secrets > Actions:

| Secret | Description |
| :--- | :--- |
| `APP_ID` | GitHub App ID |
| `APP_PRIVATE_KEY` | GitHub App private key (PEM format) |
| `GEMINI_API_KEY` | Google Gemini API key |
| `ALLOWLIST_REPO` | Private repo with allowlist (e.g., `owner/repo`) |

### GitHub App Permissions

The GitHub App must have:
-   **Actions**: Read and write
-   **Contents**: Read-only
-   **Issues**: Read and write
-   **Metadata**: Read-only

## Local Development

```bash
# Install dependencies
pip install uv
uv sync

# Run locally (set environment variables first)
export GEMINI_API_KEY="your-key"
export PAGE_URL="https://example.com/paper"
export COMMENT_BODY="@paper-helper What is the main contribution?"
export COMMENTER="test-user"
uv run process_comment.py
```

## License

MIT
