/**
 * Error handling utilities for RFC 7807 Problem responses returned by /api/v1.
 *
 * Schema in api/openapi.yaml (components.schemas.Problem):
 *   { title: string, status: number, code: string, detail?: string }
 */

/**
 * Fallback on-screen messages aligned with docs/design/user-flows.md Section 1.
 * Used when the backend returns a known error code without a `detail` field.
 */
const CODE_MESSAGES = {
  USER_NOT_FOUND: 'User not found.',
  USERNAME_TAKEN: 'This username is already taken.',
  EMAIL_TAKEN: 'This email is already registered.',
  ACCOUNT_EXISTS: 'This username or email is already registered.',
  INVALID_CREDENTIALS: 'Email or password is incorrect.',
  ITEM_IN_PENDING_OFFER:
    'This item is part of a pending offer. Accept, reject, or withdraw the offer first.',
  ITEM_HAS_PENDING_OFFERS:
    'This item has pending offers. Accept or reject them before closing it for trade.',
  ITEM_NOT_OPEN_FOR_TRADE: 'This item is not open for trade.',
  OFFER_ON_OWN_ITEM: 'You cannot make an offer for your own item.',
  EMPTY_OFFER: 'Add at least one of your items or a cash amount.',
  OFFER_NOT_PENDING: 'This offer has already been answered.',
  DATABASE_UNAVAILABLE: 'The service is temporarily unavailable. Please try again later.',
};

/** Status codes of the proxy when the backend cannot be reached (nginx, #226). */
const UNREACHABLE_STATUSES = new Set([502, 503, 504]);

export const SERVER_UNAVAILABLE_MESSAGE =
  'The server cannot be reached right now. Please try again in a moment.';

export class ApiError extends Error {
  /**
   * @param {object} options
   * @param {string} options.message - Human-readable message to display on screen
   * @param {number} options.status - HTTP status code (0 for network errors)
   * @param {string} options.code - Machine-readable Problem `code`
   * @param {string} [options.title] - Problem `title`
   * @param {string} [options.detail] - Raw Problem `detail`
   */
  constructor({ message, status, code, title = '', detail = '' }) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
    this.title = title;
    this.detail = detail;
  }
}

/**
 * Turn an RFC 7807 Problem payload (or generic HTTP error) into a readable ApiError.
 * Priority: `problem.detail` -> mapped `problem.code` -> `problem.title` -> generic fallback.
 *
 * @param {number} status
 * @param {object|null} problem
 * @returns {ApiError}
 */
export function fromProblemResponse(status, problem) {
  if (problem && typeof problem === 'object') {
    const code = typeof problem.code === 'string' ? problem.code : 'UNKNOWN_ERROR';
    const title = typeof problem.title === 'string' ? problem.title : '';
    const detail = typeof problem.detail === 'string' ? problem.detail.trim() : '';

    const message =
      detail ||
      CODE_MESSAGES[code] ||
      title ||
      `Request failed with status ${status}.`;

    return new ApiError({
      message,
      status: typeof problem.status === 'number' ? problem.status : status,
      code,
      title,
      detail,
    });
  }

  if (UNREACHABLE_STATUSES.has(status)) {
    return new ApiError({ message: SERVER_UNAVAILABLE_MESSAGE, status, code: 'SERVER_UNAVAILABLE' });
  }

  return new ApiError({
    message: `Request failed with status ${status}.`,
    status,
    code: 'HTTP_ERROR',
  });
}

/**
 * Extract a user-facing error message from any thrown error.
 *
 * @param {unknown} error
 * @returns {string}
 */
export function getErrorMessage(error) {
  if (error instanceof ApiError) {
    return error.message;
  }
  if (error instanceof Error && error.message) {
    return error.message;
  }
  return 'An unexpected error occurred. Please try again.';
}
