/**
 * Clean a collector username entered on the Explore page.
 * Trims surrounding whitespace and strips any leading `@` prefix.
 *
 * @param {string} raw
 * @returns {string}
 */
export function cleanExploreUsername(raw) {
  return String(raw ?? '')
    .trim()
    .replace(/^@+/, '')
    .trim();
}

/**
 * Validate the Explore username input.
 *
 * @param {string} raw
 * @returns {{username: string, error: string}}
 */
export function validateExploreUsername(raw) {
  const username = cleanExploreUsername(raw);
  if (!username) {
    return { username: '', error: 'Enter a username.' };
  }
  return { username, error: '' };
}
