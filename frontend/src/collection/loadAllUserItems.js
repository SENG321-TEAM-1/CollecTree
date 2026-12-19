/**
 * Load every page of a collector's items (the API caps each page at 50 items).
 *
 * @param {string} username
 * @param {(username: string, params: {limit: number, offset: number}) => Promise<Array>} fetchPage
 * @returns {Promise<Array>}
 */
export async function loadAllUserItems(username, fetchPage) {
  const items = [];
  for (let offset = 0; ; offset += 50) {
    const page = await fetchPage(username, { limit: 50, offset });
    items.push(...page);
    if (page.length < 50) return items;
  }
}
