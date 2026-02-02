# Deployment Guide

Step-by-step guide for deploying the secure Paper Helper AI system.

## Prerequisites Checklist

- [ ] GitHub App created with required permissions
- [ ] Gemini API key obtained
- [ ] Private allowlist repository created
- [ ] Both client and server repositories accessible
- [ ] Admin access to both repositories

## Step 1: Generate Secrets

### 1.1 Generate DISPATCH_SECRET

```bash
# Generate a secure 64-character hex string
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Save this value - you'll need it for both repositories.

### 1.2 Verify GitHub App Configuration

1. Go to GitHub Settings > Developer settings > GitHub Apps
2. Verify your app has these permissions:
   - Actions: Read and write
   - Contents: Read-only
   - Issues: Read and write
   - Metadata: Read-only
3. Note the App ID
4. Generate and download a private key (if not already done)

## Step 2: Configure Server Repository

### 2.1 Add Secrets to Server Repo

Navigate to: `paper-helper-server` → Settings → Secrets and variables → Actions

Add these secrets:

```
APP_ID=123456
APP_PRIVATE_KEY=-----BEGIN RSA PRIVATE KEY-----
...
-----END RSA PRIVATE KEY-----
DISPATCH_SECRET=<the-64-char-hex-string-from-step-1.1>
GEMINI_API_KEY=<your-gemini-api-key>
ALLOWLIST_REPO=owner/private-allowlist-repo
```

### 2.2 Verify Workflow File

Ensure `.github/workflows/ai-comment-server.yml` exists and is up-to-date.

Key sections to verify:
- Only `repository_dispatch` trigger (no `workflow_dispatch`)
- HMAC signature validation step is first
- Input validation step is second
- Timeout-minutes set on all steps
- Explicit permissions defined

## Step 3: Configure Allowlist Repository

### 3.1 Create Private Repository

1. Create a private repository (e.g., `paper-helper-allowlist`)
2. Ensure your GitHub App has access to this repository

### 3.2 Create allowed_users.json

Create `allowed_users.json` in the root:

```json
{
  "allowed_users": [
    "Owen-Liuyuxuan"
  ],
  "contact_message": "To request access to Paper Helper AI, please email admin@example.com or open an issue."
}
```

Commit and push this file.

## Step 4: Configure Client Repository

### 4.1 Add Secrets to Client Repo

Navigate to: `papers_reading_sharing.github.io` → Settings → Secrets and variables → Actions

Add these secrets:

```
APP_ID=123456  (same as server)
APP_PRIVATE_KEY=-----BEGIN RSA PRIVATE KEY-----
...
-----END RSA PRIVATE KEY-----
DISPATCH_SECRET=<the-same-64-char-hex-string>
```

**CRITICAL:** DISPATCH_SECRET must be identical in both repositories.

### 4.2 Verify Workflow File

Ensure `.github/workflows/ai-comment-bot.yml` exists and is up-to-date.

Key sections to verify:
- Signature generation step
- Bot detection
- URL validation with domain whitelist
- Timeout-minutes set
- Error handling

## Step 5: Test Deployment

### 5.1 Test Signature Generation (Optional)

```bash
cd paper-helper-server

# Create test payload
export PAYLOAD='{"client_repo":"test/repo","issue_number":"1","comment_body":"test","commenter":"testuser","page_url":"https://example.com","timestamp":'$(date +%s000)'}'
export SECRET="your-dispatch-secret"

node .github/scripts/generate-signature.js
```

This should output a JSON payload with signature.

### 5.2 Test Signature Validation (Optional)

```bash
# Use the output from previous step
export PAYLOAD='<json-from-previous-step>'
export SIGNATURE='<signature-from-previous-step>'
export SECRET="your-dispatch-secret"

node .github/scripts/validate-signature.js
```

Should output: `✓ Signature validation successful`

### 5.3 Test End-to-End Flow

1. Navigate to your papers website that uses utterances
2. Find or create a page with comments enabled
3. Post a comment: `@paper-helper What is this paper about?`
4. Monitor GitHub Actions:
   - Client repo workflow should start immediately
   - Server repo workflow should start within 30 seconds
5. Check the issue for AI response (should appear within 2-5 minutes)

## Step 6: Monitor Initial Deployment

### 6.1 Check Client Workflow

Navigate to: `papers_reading_sharing.github.io` → Actions

Look for:
- ✅ Workflow triggered by issue_comment
- ✅ Bot detection passed
- ✅ URL extraction successful
- ✅ Signature generated
- ✅ Dispatch successful

### 6.2 Check Server Workflow

Navigate to: `paper-helper-server` → Actions

Look for:
- ✅ Signature validation passed
- ✅ Input validation passed
- ✅ Allowlist check passed (or rejection posted)
- ✅ AI processing completed
- ✅ Response posted to issue

### 6.3 Common Issues and Solutions

**Issue: Signature mismatch**
```
Solution:
1. Verify DISPATCH_SECRET is identical in both repos
2. Check for extra spaces/newlines in secret
3. Regenerate secret if needed
```

**Issue: Allowlist not found**
```
Solution:
1. Verify ALLOWLIST_REPO format is owner/repo
2. Check GitHub App has access to allowlist repo
3. Verify allowed_users.json exists in root
```

**Issue: Timeout errors**
```
Solution:
1. Check Gemini API key is valid
2. Verify network connectivity
3. Increase timeout if needed for large pages
```

## Step 7: Add More Users

### 7.1 Update Allowlist

Edit `allowed_users.json` in allowlist repository:

```json
{
  "allowed_users": [
    "Owen-Liuyuxuan",
    "newuser1",
    "newuser2"
  ],
  "contact_message": "To request access to Paper Helper AI, please email admin@example.com"
}
```

Commit and push. Changes take effect immediately (no deployment needed).

### 7.2 Test New User

1. Have new user comment `@paper-helper <question>`
2. Verify they receive a response

## Step 8: Production Checklist

Before considering deployment complete:

- [ ] Tested with approved user - got response
- [ ] Tested with non-approved user - got rejection message
- [ ] Tested with invalid URL - got appropriate error
- [ ] Tested with very long comment - handled gracefully
- [ ] Tested with bot user - ignored correctly
- [ ] Reviewed all workflow logs - no unexpected errors
- [ ] Verified all secrets are properly configured
- [ ] Set up monitoring/alerts for workflow failures
- [ ] Documented any custom configurations
- [ ] Trained users on how to use the system

## Rollback Procedure

If issues arise after deployment:

### Quick Rollback

1. **Disable Server Workflow:**
   ```bash
   # In server repo, rename workflow file
   cd .github/workflows
   mv ai-comment-server.yml ai-comment-server.yml.disabled
   ```
   Commit and push.

2. **Notify Users:**
   Post an issue or announcement that the service is temporarily disabled.

### Partial Rollback (Signature Validation)

If only signature validation is problematic:

1. Edit server workflow
2. Change signature validation step to log-only:
   ```yaml
   - name: Validate HMAC Signature
     continue-on-error: true  # Add this line
   ```
3. Investigate logs
4. Fix signature generation/validation
5. Remove `continue-on-error` when fixed

## Maintenance Schedule

### Daily
- Check for workflow failures (set up GitHub notifications)
- Monitor Gemini API costs

### Weekly
- Review workflow logs for anomalies
- Check for security updates to actions

### Monthly
- Review and update allowlist
- Audit successful/failed requests
- Check for dependency updates

### Quarterly
- Rotate DISPATCH_SECRET
- Review and update documentation
- Security audit

## Secret Rotation

### Rotating DISPATCH_SECRET

1. Generate new secret:
   ```bash
   python3 -c "import secrets; print(secrets.token_hex(32))"
   ```

2. Update server repository secret (DISPATCH_SECRET)
3. Wait 5 minutes (signature validity window)
4. Update client repository secret (DISPATCH_SECRET)
5. Test with a comment
6. Old signatures will fail, new ones will work

### Rotating GitHub App Private Key

1. Generate new private key in GitHub App settings
2. Update APP_PRIVATE_KEY in both repositories
3. Test immediately
4. Revoke old private key in GitHub App settings

## Security Incidents

If you suspect a security incident:

1. **Immediate Actions:**
   - Disable workflows (rename .yml files)
   - Rotate DISPATCH_SECRET
   - Rotate GitHub App private key
   - Clear allowlist (temporarily)

2. **Investigation:**
   - Review all workflow runs from past 7 days
   - Check for unauthorized users in logs
   - Review allowlist changes
   - Check Gemini API usage for anomalies

3. **Recovery:**
   - Fix identified vulnerabilities
   - Update secrets
   - Restore allowlist
   - Re-enable workflows
   - Monitor closely for 48 hours

4. **Post-Incident:**
   - Document incident
   - Update security procedures
   - Notify affected users if necessary

## Support

For deployment issues:
- Review workflow logs first
- Check this deployment guide
- Consult [SECURITY.md](SECURITY.md) for security questions
- Open GitHub issue for bugs
- Contact repository owner for urgent security issues

## Version History

- **v2.0.0** (2026-02-02): HMAC authentication deployment
- **v1.0.0** (2026-01-XX): Initial deployment guide
