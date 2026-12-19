import assert from 'node:assert/strict';
import test from 'node:test';
import { formatModelCount } from './portfolioFormat.js';

test('uses singular for one model and plural otherwise', () => {
  assert.equal(formatModelCount(1), '1 model');
  assert.equal(formatModelCount(0), '0 models');
  assert.equal(formatModelCount(2), '2 models');
  assert.equal(formatModelCount(14), '14 models');
});
