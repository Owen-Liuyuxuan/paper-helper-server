/**
 * Input Validation for GitHub Actions
 * Validates and sanitizes inputs from repository_dispatch events
 */

/**
 * Validate repository format (owner/repo)
 * @param {string} repo - Repository string to validate
 * @returns {Object} - { valid: boolean, error: string|null }
 */
function validateRepository(repo) {
  if (!repo || typeof repo !== 'string') {
    return { valid: false, error: 'Repository is required and must be a string' };
  }

  const repoPattern = /^[a-zA-Z0-9_.-]+\/[a-zA-Z0-9_.-]+$/;
  if (!repoPattern.test(repo)) {
    return { valid: false, error: 'Repository must be in format owner/repo' };
  }

  const parts = repo.split('/');
  if (parts[0].length > 39 || parts[1].length > 100) {
    return { valid: false, error: 'Repository owner or name too long' };
  }

  return { valid: true, error: null };
}

/**
 * Validate issue number
 * @param {string|number} issueNumber - Issue number to validate
 * @returns {Object} - { valid: boolean, error: string|null, value: number }
 */
function validateIssueNumber(issueNumber) {
  const num = parseInt(issueNumber, 10);
  
  if (isNaN(num) || num <= 0 || num > 2147483647) {
    return { valid: false, error: 'Issue number must be a positive integer', value: null };
  }

  return { valid: true, error: null, value: num };
}

/**
 * Validate URL format
 * @param {string} url - URL to validate
 * @returns {Object} - { valid: boolean, error: string|null }
 */
function validateURL(url) {
  if (!url || typeof url !== 'string') {
    return { valid: false, error: 'URL is required and must be a string' };
  }

  try {
    const parsedUrl = new URL(url);
    
    // Only allow https URLs
    if (parsedUrl.protocol !== 'https:') {
      return { valid: false, error: 'URL must use HTTPS protocol' };
    }

    // Check URL length
    if (url.length > 2048) {
      return { valid: false, error: 'URL too long (max 2048 characters)' };
    }

    return { valid: true, error: null };
  } catch (error) {
    return { valid: false, error: 'Invalid URL format' };
  }
}

/**
 * Validate GitHub username
 * @param {string} username - Username to validate
 * @returns {Object} - { valid: boolean, error: string|null }
 */
function validateUsername(username) {
  if (!username || typeof username !== 'string') {
    return { valid: false, error: 'Username is required and must be a string' };
  }

  // GitHub username pattern: alphanumeric and hyphens, max 39 chars
  const usernamePattern = /^[a-zA-Z0-9]([a-zA-Z0-9-]{0,37}[a-zA-Z0-9])?$/;
  if (!usernamePattern.test(username)) {
    return { valid: false, error: 'Invalid GitHub username format' };
  }

  return { valid: true, error: null };
}

/**
 * Sanitize comment body
 * @param {string} comment - Comment body to sanitize
 * @returns {Object} - { sanitized: string, truncated: boolean }
 */
function sanitizeCommentBody(comment) {
  if (!comment || typeof comment !== 'string') {
    return { sanitized: '', truncated: false };
  }

  // Remove null bytes and other control characters except newlines and tabs
  let sanitized = comment.replace(/[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F]/g, '');

  // Limit length to 10,000 characters
  const maxLength = 10000;
  const truncated = sanitized.length > maxLength;
  if (truncated) {
    sanitized = sanitized.substring(0, maxLength) + '\n[... truncated]';
  }

  return { sanitized, truncated };
}

/**
 * Validate all inputs from client_payload
 * @param {Object} payload - Client payload from repository_dispatch
 * @returns {Object} - { valid: boolean, errors: string[], sanitized: Object }
 */
function validateAllInputs(payload) {
  const errors = [];
  const sanitized = {};

  // Validate repository
  const repoResult = validateRepository(payload.client_repo);
  if (!repoResult.valid) {
    errors.push(`client_repo: ${repoResult.error}`);
  } else {
    sanitized.client_repo = payload.client_repo;
  }

  // Validate issue number
  const issueResult = validateIssueNumber(payload.issue_number);
  if (!issueResult.valid) {
    errors.push(`issue_number: ${issueResult.error}`);
  } else {
    sanitized.issue_number = issueResult.value;
  }

  // Validate commenter
  const userResult = validateUsername(payload.commenter);
  if (!userResult.valid) {
    errors.push(`commenter: ${userResult.error}`);
  } else {
    sanitized.commenter = payload.commenter;
  }

  // Validate page URL
  const urlResult = validateURL(payload.page_url);
  if (!urlResult.valid) {
    errors.push(`page_url: ${urlResult.error}`);
  } else {
    sanitized.page_url = payload.page_url;
  }

  // Sanitize comment body
  const commentResult = sanitizeCommentBody(payload.comment_body);
  sanitized.comment_body = commentResult.sanitized;
  if (commentResult.truncated) {
    errors.push('comment_body: Truncated due to length');
  }

  return {
    valid: errors.length === 0,
    errors,
    sanitized
  };
}

module.exports = {
  validateRepository,
  validateIssueNumber,
  validateURL,
  validateUsername,
  sanitizeCommentBody,
  validateAllInputs
};

// For GitHub Actions inline usage
if (require.main === module) {
  const payload = JSON.parse(process.env.PAYLOAD || '{}');
  const result = validateAllInputs(payload);

  if (result.valid) {
    console.log('✓ All inputs valid');
    console.log('Sanitized inputs:', JSON.stringify(result.sanitized, null, 2));
    process.exit(0);
  } else {
    console.error('✗ Input validation failed:');
    result.errors.forEach(error => console.error(`  - ${error}`));
    process.exit(1);
  }
}
