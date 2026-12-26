/**
 * Format a model count for display ("1 model" for 1, plural otherwise).
 *
 * @param {number} count
 * @returns {string}
 */
export function formatModelCount(count) {
  return count === 1 ? '1 model' : `${count} models`;
}
