import assert from 'node:assert/strict';
import test from 'node:test';
import { SERVER_UNAVAILABLE_MESSAGE, fromProblemResponse } from './errors.js';

test('a proxy error without a Problem body says that the server cannot be reached', () => {
  for (const status of [502, 503, 504]) {
    const error = fromProblemResponse(status, null);
    assert.equal(error.message, SERVER_UNAVAILABLE_MESSAGE);
    assert.equal(error.status, status);
    assert.equal(error.code, 'SERVER_UNAVAILABLE');
  }
});

test('a Problem body of the backend keeps its own message', () => {
  const error = fromProblemResponse(503, {
    title: 'Service unavailable',
    status: 503,
    code: 'DATABASE_UNAVAILABLE',
    detail: 'The database is not reachable.',
  });
  assert.equal(error.message, 'The database is not reachable.');
  assert.equal(error.code, 'DATABASE_UNAVAILABLE');
});

test('other errors without a Problem body keep the generic message', () => {
  assert.equal(fromProblemResponse(500, null).message, 'Request failed with status 500.');
});
