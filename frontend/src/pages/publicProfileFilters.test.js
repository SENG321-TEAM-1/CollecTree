import assert from 'node:assert/strict';
import test from 'node:test';
import {
  EMPTY_FILTERS,
  buildItemFilterParams,
  collectFilterOptions,
  formatCollectionCount,
  hasActiveFilters,
  isUserNotFoundError,
  loadAllFilteredItems,
} from './publicProfileFilters.js';

test('buildItemFilterParams trims values and omits empty filters', () => {
  assert.deepEqual(buildItemFilterParams(EMPTY_FILTERS), {
    brand: undefined,
    scale: undefined,
    series: undefined,
    limit: 50,
    offset: 0,
  });

  assert.deepEqual(
    buildItemFilterParams({ brand: ' MiniGT ', scale: '1:64', series: '   ' }, 20, 5),
    {
      brand: 'MiniGT',
      scale: '1:64',
      series: undefined,
      limit: 20,
      offset: 5,
    },
  );
});

test('loadAllFilteredItems fetches every page of 50 items and passes filters on', async () => {
  const all = Array.from({ length: 60 }, (_, idx) => ({ id: idx + 1 }));
  const calls = [];

  const result = await loadAllFilteredItems(
    'berke_diecast',
    { brand: 'MiniGT', scale: '1:64', series: '' },
    async (username, params) => {
      calls.push({ username, params });
      return all.slice(params.offset, params.offset + params.limit);
    },
  );

  assert.equal(result.length, 60);
  assert.equal(result[0].id, 1);
  assert.equal(result[59].id, 60);
  assert.deepEqual(calls, [
    {
      username: 'berke_diecast',
      params: { brand: 'MiniGT', scale: '1:64', series: undefined, limit: 50, offset: 0 },
    },
    {
      username: 'berke_diecast',
      params: { brand: 'MiniGT', scale: '1:64', series: undefined, limit: 50, offset: 50 },
    },
  ]);
});

test('loadAllFilteredItems stops after an empty trailing page on exact multiples of 50', async () => {
  const all = Array.from({ length: 50 }, (_, idx) => ({ id: idx + 1 }));
  let pageCount = 0;

  const result = await loadAllFilteredItems('ata_minigt', EMPTY_FILTERS, async (_, params) => {
    pageCount += 1;
    return all.slice(params.offset, params.offset + params.limit);
  });

  assert.equal(result.length, 50);
  assert.equal(pageCount, 2);
});

test('hasActiveFilters detects selected brand, scale, or series', () => {
  assert.equal(hasActiveFilters(EMPTY_FILTERS), false);
  assert.equal(hasActiveFilters({ brand: '  ', scale: '', series: '' }), false);
  assert.equal(hasActiveFilters({ brand: 'MiniGT', scale: '', series: '' }), true);
  assert.equal(hasActiveFilters({ brand: '', scale: '1:64', series: '' }), true);
  assert.equal(hasActiveFilters({ brand: '', scale: '', series: 'Boulevard' }), true);
});

test('collectFilterOptions deduplicates, sorts, and skips blank series', () => {
  const options = collectFilterOptions([
    { model: { brand: 'MiniGT', scale: '1:64', series: '' } },
    { model: { brand: 'Hot Wheels', scale: '1:18', series: null } },
    { model: { brand: 'Hot Wheels', scale: '1:64', series: 'Car Culture Japan Historics' } },
  ]);

  assert.deepEqual(options, {
    brands: ['Hot Wheels', 'MiniGT'],
    scales: ['1:18', '1:64'],
    series: ['Car Culture Japan Historics'],
  });
});

test('formatCollectionCount handles singular, plural, and missing counts', () => {
  assert.equal(formatCollectionCount(1), '1 collection item');
  assert.equal(formatCollectionCount(0), '0 collection items');
  assert.equal(formatCollectionCount(12), '12 collection items');
  assert.equal(formatCollectionCount(undefined), '');
});

test('isUserNotFoundError detects 404 status and USER_NOT_FOUND code', () => {
  assert.equal(isUserNotFoundError({ status: 404, code: 'HTTP_ERROR' }), true);
  assert.equal(isUserNotFoundError({ status: 400, code: 'USER_NOT_FOUND' }), true);
  assert.equal(isUserNotFoundError({ status: 500, code: 'INTERNAL_ERROR' }), false);
  assert.equal(isUserNotFoundError(null), false);
});
