import assert from 'node:assert/strict';
import test from 'node:test';
import { loadAllUserItems } from './loadAllUserItems.js';

test('loads every page when a collector owns more than 50 items', async () => {
  const page0 = Array.from({ length: 50 }, (_, i) => ({ id: i + 1 }));
  const page1 = [{ id: 51 }, { id: 52 }];
  const calls = [];

  const items = await loadAllUserItems('ata', async (username, params) => {
    calls.push({ username, params });
    return params.offset === 0 ? page0 : page1;
  });

  assert.equal(items.length, 52);
  assert.equal(items[0].id, 1);
  assert.equal(items[51].id, 52);
  assert.deepEqual(calls, [
    { username: 'ata', params: { limit: 50, offset: 0 } },
    { username: 'ata', params: { limit: 50, offset: 50 } },
  ]);
});
