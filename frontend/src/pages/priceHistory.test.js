import assert from 'node:assert/strict';
import test from 'node:test';
import { latestPrice, priceHistoryTitle } from './priceHistory.js';

test('priceHistoryTitle uses the brand and name of the model', () => {
  assert.equal(
    priceHistoryTitle({ brand: 'MiniGT', name: 'Nissan Skyline GT-R (R34)' }, '7'),
    'MiniGT — Nissan Skyline GT-R (R34)',
  );
});

test('priceHistoryTitle falls back to the model id', () => {
  assert.equal(priceHistoryTitle(null, '7'), 'Model #7');
  assert.equal(priceHistoryTitle({ brand: 'MiniGT' }, '7'), 'Model #7');
});

test('latestPrice returns the last point, or null without points', () => {
  const points = [
    { date: '2026-12-01', price: 600 },
    { date: '2026-12-02', price: 650.5 },
  ];
  assert.deepEqual(latestPrice(points), { date: '2026-12-02', price: 650.5 });
  assert.equal(latestPrice([]), null);
});
