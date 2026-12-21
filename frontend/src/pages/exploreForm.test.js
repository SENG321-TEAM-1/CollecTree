import assert from 'node:assert/strict';
import test from 'node:test';
import { cleanExploreUsername, validateExploreUsername } from './exploreForm.js';

test('trims surrounding spaces and strips a leading @ from the username', () => {
  assert.equal(cleanExploreUsername('  ata_minigt  '), 'ata_minigt');
  assert.equal(cleanExploreUsername('@ata_minigt'), 'ata_minigt');
  assert.equal(cleanExploreUsername('  @ata_minigt  '), 'ata_minigt');
  assert.equal(cleanExploreUsername('@@ata_minigt'), 'ata_minigt');
});

test('returns an error when the cleaned username is empty', () => {
  assert.deepEqual(validateExploreUsername(''), {
    username: '',
    error: 'Enter a username.',
  });
  assert.deepEqual(validateExploreUsername('   '), {
    username: '',
    error: 'Enter a username.',
  });
  assert.deepEqual(validateExploreUsername('  @  '), {
    username: '',
    error: 'Enter a username.',
  });
});

test('accepts a non-empty cleaned username', () => {
  assert.deepEqual(validateExploreUsername(' @berke '), {
    username: 'berke',
    error: '',
  });
});
