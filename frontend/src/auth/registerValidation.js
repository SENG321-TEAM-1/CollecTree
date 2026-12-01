import { ApiError, getErrorMessage } from '../api/errors';

/**
 * Registration rules from US-01 (#4) and `RegisterRequest` in api/openapi.yaml.
 * The backend checks the same rules; checking them here first lets the form
 * show the error under the field without a round trip.
 */
export const USERNAME_MIN = 3;
export const USERNAME_MAX = 30;
export const USERNAME_PATTERN = /^[A-Za-z0-9_.-]+$/;
export const PASSWORD_MIN = 8;
/** bcrypt refuses passwords longer than 72 bytes (not characters). */
export const PASSWORD_MAX_BYTES = 72;

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export const FIELDS = ['username', 'email', 'password'];

/**
 * @param {{username: string, email: string, password: string}} values
 * @returns {Record<string, string>} One message per invalid field; empty when valid.
 */
export function validateRegistration({ username, email, password }) {
  const errors = {};

  if (!username) {
    errors.username = 'Enter a username.';
  } else if (username.length < USERNAME_MIN || username.length > USERNAME_MAX) {
    errors.username = `Use ${USERNAME_MIN} to ${USERNAME_MAX} characters.`;
  } else if (!USERNAME_PATTERN.test(username)) {
    errors.username = 'Use only letters, digits, and _ . -';
  }

  if (!email) {
    errors.email = 'Enter your email address.';
  } else if (!EMAIL_PATTERN.test(email)) {
    errors.email = 'Enter a valid email address.';
  }

  if (!password) {
    errors.password = 'Enter a password.';
  } else if (password.length < PASSWORD_MIN) {
    errors.password = `Use at least ${PASSWORD_MIN} characters.`;
  } else if (new TextEncoder().encode(password).length > PASSWORD_MAX_BYTES) {
    errors.password = 'This password is too long. Use a shorter one.';
  }

  return errors;
}

/** 409 codes of `register` that belong to one field. */
const CONFLICT_FIELDS = {
  USERNAME_TAKEN: 'username',
  EMAIL_TAKEN: 'email',
};

/**
 * Split an error of `register` into messages under the fields and a message
 * above the form.
 *
 * - `409 USERNAME_TAKEN` / `EMAIL_TAKEN`: under the username or email field.
 * - `400`: the backend `detail` reads "field: message; field: message"; each
 *   part that names a field goes under that field.
 * - Anything else (for example `ACCOUNT_EXISTS` or a network error): above the form.
 *
 * @param {unknown} error
 * @returns {{fieldErrors: Record<string, string>, formError: string}}
 */
export function describeRegisterError(error) {
  if (error instanceof ApiError) {
    const field = CONFLICT_FIELDS[error.code];
    if (error.status === 409 && field) {
      return { fieldErrors: { [field]: error.message }, formError: '' };
    }

    if (error.status === 400 && error.detail) {
      const fieldErrors = {};
      const rest = [];
      error.detail.split('; ').forEach((part) => {
        const match = /^(\w+): (.+)$/.exec(part);
        if (match && FIELDS.includes(match[1]) && !fieldErrors[match[1]]) {
          fieldErrors[match[1]] = match[2];
        } else {
          rest.push(part);
        }
      });
      return { fieldErrors, formError: rest.join('; ') };
    }
  }

  return { fieldErrors: {}, formError: getErrorMessage(error) };
}
