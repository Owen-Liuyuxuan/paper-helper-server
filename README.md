# Paper Helper Server

AI-powered Q&A server for [papers_reading_sharing.github.io](https://owen-liuyuxuan.github.io/papers_reading_sharing.github.io/).

## Overview

This repository serves as the backend for the Paper Helper comment bot. When users comment `@paper-helper <question>` on utterances issues, this server:

1. Validates HMAC signature from client
2. Validates all inputs
3. Checks user against allowlist
4. Fetches the page content
5. Processes the question with Google Gemini
6. Posts the response back to the issue

## Architecture

```
Client Repo (papers_reading_sharing.github.io)
│
├── User comments @paper-helper
│   └── Client workflow (self-contained)
│       ├── Generates HMAC signature inline
│       └── Triggers repository_dispatch ──────────────────┐
│                                                          ▼
│                                      ┌────────────────────────────────┐
│                                      │   This Repo (Server)           │
│                                      │                                │
│                                      │  1. Validate HMAC signature    │
│                                      │  2. Validate inputs            │
│                                      │  3. Check allowlist            │
│                                      │  4. Fetch page content         │
│                                      │  5. Call Gemini API            │
│                                      │  6. Post response              │
│                                      └────────────────────────────────┘
```

## Security Features

### HMAC Authentication
- All repository_dispatch events must be signed with HMAC-SHA256
- Signature includes timestamp (5-minute validity window)
- Prevents unauthorized workflow triggers and replay attacks

### Input Validation
- Comprehensive validation of all inputs (URLs, usernames, issue numbers)
- Sanitization of comment bodies
- Protection against injection attacks

### Authorization
- User allowlist maintained in separate private repository
- Only approved users can use the service

### Minimal Permissions
- Explicit minimal permissions for all workflows
- Scoped GitHub App tokens

See [SECURITY.md](docs/SECURITY.md) for complete security documentation.

## Setup

### Prerequisites

- GitHub App with required permissions
- Google Gemini API access
- Two repositories: client (public) and server (this repo)
- Private allowlist repository

### Required Secrets

Configure these in repository Settings > Secrets > Actions:

| Secret | Description | Location |
| :--- | :--- | :--- |
| `APP_ID` | GitHub App ID | Both repos |
| `APP_PRIVATE_KEY` | GitHub App private key (PEM format) | Both repos |
| `DISPATCH_SECRET` | Shared secret for HMAC signing (32+ bytes) | Both repos |
| `GEMINI_API_KEY` | Google Gemini API key | Server only |
| `ALLOWLIST_REPO` | Private repo with allowlist (e.g., `owner/repo`) | Server only |

### Generate DISPATCH_SECRET

```bash
# Generate a secure random secret (use this in both repos)
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### GitHub App Permissions

The GitHub App must have:
- **Actions**: Read and write
- **Contents**: Read-only
- **Issues**: Read and write
- **Metadata**: Read-only

### Allowlist Configuration

Create a private repository with `allowed_users.json`:

```json
{
  "allowed_users": ["user1", "user2", "user3"],
  "contact_message": "Please email admin@example.com to request access."
}
```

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

uv run src/main.py
```

## Testing

### Test Signature Generation (Client)

```bash
# In client repository
node paper-helper-server/.github/scripts/generate-signature.js
```

### Test Signature Validation (Server)

```bash
# In server repository
export PAYLOAD='{"client_repo":"owner/repo","issue_number":"1","comment_body":"test","commenter":"user","page_url":"https://example.com","timestamp":1234567890}'
export SIGNATURE="your-signature-here"
export SECRET="your-secret-here"

node .github/scripts/validate-signature.js
```

### Test Input Validation

```bash
export PAYLOAD='{"client_repo":"owner/repo","issue_number":"1","comment_body":"test","commenter":"user","page_url":"https://example.com"}'

node .github/scripts/validate-inputs.js
```

## Deployment

### Initial Deployment

1. **Configure Secrets:**
   - Generate DISPATCH_SECRET
   - Add all secrets to both repositories
   - Verify GitHub App is properly configured

2. **Deploy Server:**
   - Push server workflow to main branch
   - Test with manual repository_dispatch (using signature)
   - Verify signature validation works

3. **Deploy Client:**
   - Push client workflow to main branch
   - Test with actual comment on utterances issue
   - Verify end-to-end flow

### Rollout Strategy

1. **Stage 1:** Deploy server with permissive mode (logs signature errors but doesn't fail)
2. **Stage 2:** Deploy client with signature generation
3. **Stage 3:** Enable signature enforcement on server
4. **Stage 4:** Monitor for 1 week
5. **Stage 5:** Production ready

## Monitoring

### Key Metrics

- Workflow success rate
- Average processing time
- API costs (Gemini)
- Error rates by type

### Logs to Review

- GitHub Actions workflow logs
- Signature validation failures
- Input validation failures
- Gemini API errors

### Alerts to Configure

- Workflow failures
- Signature validation failures (potential security issue)
- High API costs
- Allowlist fetch failures

## Troubleshooting

### "Signature mismatch" Error

- Verify DISPATCH_SECRET is identical in both repos
- Check timestamp is within 5-minute window
- Verify payload format matches exactly

### "Not on allowlist" Error

- Check user is in allowed_users.json
- Verify ALLOWLIST_REPO secret is correct
- Check GitHub App has access to allowlist repo

### "Timeout" Error

- Check Gemini API is responding
- Verify network connectivity
- Review page complexity (very large pages may timeout)

### "Invalid inputs" Error

- Verify comment format
- Check URL is HTTPS
- Ensure issue number is valid

## Project Structure

```
paper-helper-server/
├── .github/
│   ├── workflows/
│   │   └── ai-comment-server.yml    # Main server workflow
│   └── scripts/
│       ├── validate-signature.js     # HMAC validation
│       ├── validate-inputs.js        # Input validation
│       └── generate-signature.js     # Signature generation (for testing)
├── docs/
│   └── SECURITY.md                   # Security documentation
├── src/
│   ├── agent/
│   │   ├── researcher.py             # Main AI agent
│   │   └── prompts.py                # Prompt templates
│   ├── providers/
│   │   ├── gemini.py                 # Gemini API provider
│   │   └── pdf.py                    # PDF processing
│   ├── tools/
│   │   └── scraper.py                # Web scraping
│   ├── config.py                     # Configuration
│   └── main.py                       # Entry point
├── pyproject.toml                    # Dependencies
└── README.md                         # This file
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly (including security features)
5. Submit a pull request

### Security Considerations

- Never commit secrets
- Test with invalid/malicious inputs
- Verify error handling
- Update SECURITY.md if needed
- Report security issues privately

## License

MIT

## Support

For issues and questions:
- GitHub Issues: For bugs and feature requests
- Security Issues: Contact repository owner privately (see SECURITY.md)

## Changelog

### v2.0.0 (2026-02-02)

- ✨ Added HMAC signature authentication
- ✨ Comprehensive input validation
- ✨ Enhanced error handling
- ✨ Security documentation
- 🔒 Removed workflow_dispatch trigger
- 🔒 Minimal explicit permissions
- 📝 Improved logging

### v1.0.0 (2026-01-XX)

- Initial release
- Basic allowlist authorization
- Gemini integration
- PDF processing
