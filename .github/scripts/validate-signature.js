/**
 * HMAC Signature Validation for GitHub Actions
 * Validates signatures from repository_dispatch events to prevent unauthorized access
 */

const crypto = require('crypto');

/**
 * Validate HMAC-SHA256 signature with timestamp freshness check
 * @param {Object} payload - The client_payload from repository_dispatch
 * @param {string} signature - The HMAC signature to validate
 * @param {string} secret - The shared secret for HMAC
 * @param {number} maxAgeMinutes - Maximum age of timestamp in minutes (default: 5)
 * @returns {Object} - { valid: boolean, error: string|null }
 */
function validateSignature(payload, signature, secret, maxAgeMinutes = 5) {
  try {
    // Check if signature exists
    if (!signature || typeof signature !== 'string') {
      return {
        valid: false,
        error: 'Missing or invalid signature format'
      };
    }

    // Check if timestamp exists in payload
    if (!payload.timestamp || typeof payload.timestamp !== 'number') {
      return {
        valid: false,
        error: 'Missing or invalid timestamp in payload'
      };
    }

    // Check timestamp freshness (prevent replay attacks)
    const now = Date.now();
    const age = now - payload.timestamp;
    const maxAge = maxAgeMinutes * 60 * 1000; // Convert to milliseconds

    if (age < 0) {
      return {
        valid: false,
        error: 'Timestamp is in the future'
      };
    }

    if (age > maxAge) {
      return {
        valid: false,
        error: `Timestamp too old (${Math.floor(age / 1000)}s ago, max ${maxAgeMinutes * 60}s)`
      };
    }

    // Create canonical payload string (same as client)
    const canonicalPayload = JSON.stringify({
      client_repo: payload.client_repo,
      issue_number: payload.issue_number,
      comment_body: payload.comment_body,
      commenter: payload.commenter,
      page_url: payload.page_url,
      timestamp: payload.timestamp
    });

    // Compute expected signature
    const hmac = crypto.createHmac('sha256', secret);
    hmac.update(canonicalPayload);
    const expectedSignature = hmac.digest('hex');

    // Constant-time comparison to prevent timing attacks
    const signaturesMatch = crypto.timingSafeEqual(
      Buffer.from(signature, 'hex'),
      Buffer.from(expectedSignature, 'hex')
    );

    if (!signaturesMatch) {
      return {
        valid: false,
        error: 'Signature mismatch'
      };
    }

    return {
      valid: true,
      error: null
    };
  } catch (error) {
    return {
      valid: false,
      error: `Validation error: ${error.message}`
    };
  }
}

module.exports = { validateSignature };

// For GitHub Actions inline usage
if (require.main === module) {
  const payload = JSON.parse(process.env.PAYLOAD || '{}');
  const signature = process.env.SIGNATURE || '';
  const secret = process.env.SECRET || '';

  const result = validateSignature(payload, signature, secret);

  if (result.valid) {
    console.log('✓ Signature validation successful');
    process.exit(0);
  } else {
    console.error(`✗ Signature validation failed: ${result.error}`);
    process.exit(1);
  }
}
