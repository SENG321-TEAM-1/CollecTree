import assert from 'node:assert/strict';
import test from 'node:test';
import { formatOfferStatus, validateOfferForm } from './offerForm.js';

test('rejects an empty offer with no items and no positive cash (BR-06)', () => {
  const empty = validateOfferForm({ offeredItemIds: [], cashAmount: '' });
  assert.equal(empty.formError, 'Add at least one of your items or a cash amount.');

  const zero = validateOfferForm({ offeredItemIds: [], cashAmount: '0' });
  assert.equal(zero.formError, 'Add at least one of your items or a cash amount.');
});

test('accepts items only, cash only, or both', () => {
  const itemsOnly = validateOfferForm({ offeredItemIds: [12], cashAmount: '' });
  assert.equal(itemsOnly.formError, '');
  assert.deepEqual(itemsOnly.fieldErrors, {});

  const cashOnly = validateOfferForm({ offeredItemIds: [], cashAmount: '600.00' });
  assert.equal(cashOnly.formError, '');
  assert.deepEqual(cashOnly.fieldErrors, {});

  const combo = validateOfferForm({ offeredItemIds: [12], cashAmount: '150' });
  assert.equal(combo.formError, '');
  assert.deepEqual(combo.fieldErrors, {});
});

test('rejects negative or invalid cash amounts', () => {
  const negative = validateOfferForm({ offeredItemIds: [12], cashAmount: '-50' });
  assert.equal(negative.fieldErrors.cashAmount, 'Cash amount cannot be negative.');

  const malformed = validateOfferForm({ offeredItemIds: [12], cashAmount: '12.345' });
  assert.equal(malformed.fieldErrors.cashAmount, 'Enter an amount such as 150 or 150.00.');
});

test('formats all 5 offer statuses for display', () => {
  assert.equal(formatOfferStatus('PENDING'), 'Pending');
  assert.equal(formatOfferStatus('ACCEPTED'), 'Accepted');
  assert.equal(formatOfferStatus('REJECTED'), 'Rejected');
  assert.equal(formatOfferStatus('WITHDRAWN'), 'Withdrawn');
  assert.equal(formatOfferStatus('CANCELLED'), 'Cancelled');
});
