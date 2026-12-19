import { ApiError, getErrorMessage } from './errors.js';

/**
 * Split an API error into messages under form fields and one message above the form.
 *
 * A `400` from the backend has a `detail` of the form "field: message; field: message"
 * (see `backend/app/core/errors.py`). Each part that names one of `fields` goes under
 * that field; the other parts, and every other error, go above the form.
 *
 * @param {unknown} error
 * @param {string[]} fields - Field names as they appear in the request body
 * @returns {{fieldErrors: Record<string, string>, formError: string}}
 */
export function splitFieldErrors(error, fields) {
  if (error instanceof ApiError && error.status === 400 && error.detail) {
    const fieldErrors = {};
    const rest = [];
    error.detail.split('; ').forEach((part) => {
      const match = /^(\w+): (.+)$/.exec(part);
      if (match && fields.includes(match[1]) && !fieldErrors[match[1]]) {
        fieldErrors[match[1]] = match[2];
      } else {
        rest.push(part);
      }
    });
    return { fieldErrors, formError: rest.join('; ') };
  }

  return { fieldErrors: {}, formError: getErrorMessage(error) };
}
