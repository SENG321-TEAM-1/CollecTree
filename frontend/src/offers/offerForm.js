export const OFFER_FIELDS = ['targetItemId', 'offeredItemIds', 'cashAmount'];

const CASH_PATTERN = /^\d{1,10}(\.\d{1,2})?$/;

/**
 * Validate the Make Offer form (`NewOffer` in api/openapi.yaml, BR-06).
 *
 * @param {{offeredItemIds: number[], cashAmount: string}} values
 * @returns {{fieldErrors: Record<string, string>, formError: string}}
 */
export function validateOfferForm({ offeredItemIds, cashAmount }) {
  const fieldErrors = {};
  const trimmed = cashAmount.trim();

  let cash = 0;
  if (trimmed !== '') {
    if (trimmed.startsWith('-')) {
      fieldErrors.cashAmount = 'Cash amount cannot be negative.';
    } else if (!CASH_PATTERN.test(trimmed)) {
      fieldErrors.cashAmount = 'Enter an amount such as 150 or 150.00.';
    } else {
      cash = Number(trimmed);
    }
  }

  if (Object.keys(fieldErrors).length === 0 && offeredItemIds.length === 0 && cash <= 0) {
    return {
      fieldErrors,
      formError: 'Add at least one of your items or a cash amount.',
    };
  }

  return { fieldErrors, formError: '' };
}

const STATUS_LABELS = {
  PENDING: 'Pending',
  ACCEPTED: 'Accepted',
  REJECTED: 'Rejected',
  WITHDRAWN: 'Withdrawn',
  CANCELLED: 'Cancelled',
};

export function formatOfferStatus(status) {
  return STATUS_LABELS[status] || status;
}
