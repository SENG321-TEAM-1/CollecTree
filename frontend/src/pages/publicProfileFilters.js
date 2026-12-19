import { loadAllUserItems } from '../collection/loadAllUserItems.js';

/**
 * Helpers for filtering and displaying a collector's public profile (US-04, #63).
 */

export const PAGE_SIZE = 50;

export const EMPTY_FILTERS = Object.freeze({
  brand: '',
  scale: '',
  series: '',
});

export const EMPTY_FILTER_OPTIONS = Object.freeze({
  brands: [],
  scales: [],
  series: [],
});

/**
 * Build query parameters for `listUserItems`, omitting blank filter fields.
 *
 * @param {{ brand?: string, scale?: string, series?: string }} filters
 * @param {number} [limit]
 * @param {number} [offset]
 */
export function buildItemFilterParams(filters = EMPTY_FILTERS, limit = PAGE_SIZE, offset = 0) {
  const brand = (filters?.brand || '').trim();
  const scale = (filters?.scale || '').trim();
  const series = (filters?.series || '').trim();

  return {
    brand: brand || undefined,
    scale: scale || undefined,
    series: series || undefined,
    limit,
    offset,
  };
}

/**
 * Load every page of a collector's items (50 per page), forwarding active filters to `loadAllUserItems`.
 *
 * @param {string} username
 * @param {{ brand?: string, scale?: string, series?: string }} filters
 * @param {(username: string, params: object) => Promise<Array>} fetchPage
 * @returns {Promise<Array>}
 */
export function loadAllFilteredItems(username, filters, fetchPage) {
  return loadAllUserItems(username, (target, pageParams) =>
    fetchPage(target, buildItemFilterParams(filters, pageParams.limit, pageParams.offset)),
  );
}

/**
 * Return true when at least one collection filter is selected.
 *
 * @param {{ brand?: string, scale?: string, series?: string }} filters
 * @returns {boolean}
 */
export function hasActiveFilters(filters = EMPTY_FILTERS) {
  return Boolean(
    filters?.brand?.trim() || filters?.scale?.trim() || filters?.series?.trim(),
  );
}

/**
 * Extract sorted unique brand, scale, and non-empty series options from collection items.
 *
 * @param {Array<{ model?: { brand?: string, scale?: string, series?: string | null } }>} items
 */
export function collectFilterOptions(items = []) {
  const brands = new Set();
  const scales = new Set();
  const series = new Set();

  for (const item of items) {
    const brand = item?.model?.brand?.trim();
    const scale = item?.model?.scale?.trim();
    const seriesName = item?.model?.series?.trim();
    if (brand) brands.add(brand);
    if (scale) scales.add(scale);
    if (seriesName) series.add(seriesName);
  }

  const sortAlpha = (a, b) => a.localeCompare(b);
  return {
    brands: [...brands].sort(sortAlpha),
    scales: [...scales].sort(sortAlpha),
    series: [...series].sort(sortAlpha),
  };
}

/**
 * Format the total collection item count for the profile header.
 *
 * @param {number | null | undefined} count
 * @returns {string}
 */
export function formatCollectionCount(count) {
  if (typeof count !== 'number') return '';
  return count === 1 ? '1 collection item' : `${count} collection items`;
}

/**
 * Return true if an API error represents an unknown user (404 / USER_NOT_FOUND).
 *
 * @param {unknown} error
 * @returns {boolean}
 */
export function isUserNotFoundError(error) {
  if (!error || typeof error !== 'object') return false;
  return error.status === 404 || error.code === 'USER_NOT_FOUND';
}
