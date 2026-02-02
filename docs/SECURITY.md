# Security Documentation

This document describes the security architecture and practices for the Paper Helper AI system.

## Architecture Overview

The Paper Helper AI system uses a client-server architecture with GitHub Actions workflows:

```
User Comment → Client Workflow → HMAC Signing → Server Workflow → AI Processing → Response
```

## Security Measures

### 1. HMAC Signature Authentication

**Purpose:** Prevent unauthorized repository_dispatch events from triggering the server workflow.

**Implementation:**
- Client workflow generates HMAC-SHA256 signature using a shared secret
- Signature includes timestamp to prevent replay attacks
- Server validates signature before processing any request
- Timestamp must be within 5 minutes of current time

**Key Components:**
- `DISPATCH_SECRET`: Shared secret stored in both repositories
- Signature covers: client_repo, issue_number, comment_body, commenter, page_url, timestamp
- Constant-time comparison prevents timing attacks

### 2. Input Validation

**Client-Side Validation:**
- Bot detection (excludes bots from processing)
- Comment length limits (max 10,000 characters)
- URL format validation (HTTPS only)
- Domain whitelist enforcement

**Server-Side Validation:**
- Repository format validation (owner/repo pattern)
- Issue number validation (positive integer)
- Username format validation (GitHub username rules)
- URL validation (HTTPS protocol required)
- Comment body sanitization (removes control characters)

### 3. Authorization

**Allowlist System:**
- Maintained in separate private repository
- Checked before processing each request
- Users not on allowlist receive rejection message
- Allowlist stored as JSON: `{"allowed_users": ["user1", "user2"], "contact_message": "..."}`

### 4. Minimal Permissions

**Client Workflow Permissions:**
```yaml
permissions:
  issues: read
  contents: read
```

**Server Workflow Permissions:**
```yaml
permissions:
  contents: read
  issues: write
  actions: write
```

**GitHub App Permissions:**
- Actions: Read and write
- Contents: Read-only
- Issues: Read and write
- Metadata: Read-only

### 5. Error Handling

**Principles:**
- Never expose internal errors to users
- Always provide user-facing error messages
- Log detailed errors for debugging
- Create response.md even on errors
- Handle all external API failures gracefully

**Error Categories:**
- Validation errors → User-friendly rejection message
- Authentication errors → Silent failure (no notification)
- Processing errors → Generic error message to user
- Network errors → Retry message

### 6. Rate Limiting

**Current Implementation:**
- Natural rate limiting via GitHub Actions concurrency
- Workflow_dispatch disabled (prevents manual spam)
- Each comment triggers maximum one workflow run

**Future Enhancements:**
- Track requests per user per time window
- Implement explicit rate limiting (e.g., 5 requests per hour per user)

## Threat Model

### Threats Mitigated

1. **Unauthorized Workflow Trigger**
   - **Threat:** Attacker sends unauthorized repository_dispatch events
   - **Mitigation:** HMAC signature validation

2. **Replay Attacks**
   - **Threat:** Attacker reuses valid signed payload
   - **Mitigation:** Timestamp validation (5-minute window)

3. **User Impersonation**
   - **Threat:** User A triggers workflow claiming to be User B
   - **Mitigation:** workflow_dispatch removed; signature validation

4. **Input Injection**
   - **Threat:** Malicious input in comment body or URLs
   - **Mitigation:** Input sanitization and validation

5. **Unauthorized Access**
   - **Threat:** Non-approved users accessing AI service
   - **Mitigation:** Allowlist authorization

6. **Information Disclosure**
   - **Threat:** Internal errors exposed to users
   - **Mitigation:** Generic error messages, detailed logging only

### Residual Risks

1. **GitHub App Token Compromise**
   - **Risk:** If APP_PRIVATE_KEY is compromised, attacker gains full access
   - **Mitigation:** Rotate keys regularly, monitor GitHub App activity
   - **Severity:** High

2. **DISPATCH_SECRET Leakage**
   - **Risk:** If shared secret leaks, authentication can be bypassed
   - **Mitigation:** Rotate secret, audit secret access
   - **Severity:** High

3. **Allowlist Repository Access**
   - **Risk:** Attacker modifies allowlist to gain access
   - **Mitigation:** Restrict repository access, enable audit logs
   - **Severity:** Medium

4. **API Cost Abuse**
   - **Risk:** Allowed users generate excessive Gemini API costs
   - **Mitigation:** Implement rate limiting, monitor costs
   - **Severity:** Medium

5. **Denial of Service**
   - **Risk:** Flood of valid requests overwhelms system
   - **Mitigation:** GitHub Actions concurrency limits, rate limiting
   - **Severity:** Low

## Security Checklist

### Initial Setup

- [ ] Generate strong DISPATCH_SECRET (32+ random bytes)
- [ ] Configure all required secrets in both repositories
- [ ] Set up GitHub App with minimal required permissions
- [ ] Create private allowlist repository with restricted access
- [ ] Test signature validation with invalid signatures
- [ ] Verify workflow_dispatch is disabled on server

### Regular Maintenance

- [ ] Review GitHub Actions logs weekly
- [ ] Monitor Gemini API usage and costs
- [ ] Audit allowlist changes monthly
- [ ] Update dependencies (actions/checkout, etc.)
- [ ] Review and rotate secrets every 90 days
- [ ] Check for security advisories

### Incident Response

If security incident suspected:

1. **Immediately:**
   - Disable workflows (both client and server)
   - Rotate DISPATCH_SECRET
   - Rotate GitHub App private key

2. **Investigate:**
   - Review GitHub Actions logs
   - Check allowlist for unauthorized changes
   - Review recent comments and responses
   - Check Gemini API usage for anomalies

3. **Remediate:**
   - Remove unauthorized users from allowlist
   - Update any compromised credentials
   - Re-enable workflows after verification
   - Document incident and lessons learned

## Best Practices

### For Administrators

1. **Secret Management:**
   - Use strong, randomly generated secrets
   - Never commit secrets to code
   - Rotate secrets on schedule
   - Use separate secrets for different environments

2. **Access Control:**
   - Restrict repository access to minimum required users
   - Use branch protection rules
   - Enable audit logging
   - Review access regularly

3. **Monitoring:**
   - Set up alerts for workflow failures
   - Monitor API usage and costs
   - Review logs regularly
   - Track allowlist changes

### For Developers

1. **Code Changes:**
   - Never disable security checks
   - Validate all inputs
   - Use parameterized queries/commands
   - Handle errors gracefully
   - Test security features

2. **Pull Requests:**
   - Review security implications
   - Test with invalid inputs
   - Verify error handling
   - Check for information leakage
   - Update documentation

## Security Contacts

For security issues, contact:
- Repository owner: Owen-Liuyuxuan
- Email: [configured in GitHub profile]

**Do not disclose security vulnerabilities in public issues.**

## Version History

- **v2.0.0** (2026-02-02): HMAC authentication, comprehensive validation
- **v1.0.0** (2026-01-XX): Initial release with basic allowlist

## References

- [GitHub Actions Security Best Practices](https://docs.github.com/en/actions/security-guides/security-hardening-for-github-actions)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [HMAC Authentication](https://en.wikipedia.org/wiki/HMAC)
