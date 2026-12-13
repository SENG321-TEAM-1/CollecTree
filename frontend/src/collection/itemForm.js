import { apiClient } from '../api/client';
import { ApiError } from '../api/errors';
import { splitFieldErrors } from '../api/fieldErrors';

/** Fields of `UpdateCollectionItem` in api/openapi.yaml; the model cannot be changed (BR-19). */
export const ITEM_FIELDS = ['purchasePrice', 'purchaseDate', 'openForTrade'];

/** Fields of `NewCollectionItem` in api/openapi.yaml. */
export const NEW_ITEM_FIELDS = ['modelId', ...ITEM_FIELDS];

/** `purchase_price` is NUMERIC(12, 2): at most 10 digits before the point and 2 after it. */
const PRICE_PATTERN = /^\d{1,10}(\.\d{1,2})?$/;
const DATE_PATTERN = /^\d{4}-\d{2}-\d{2}$/;

/** The form values of an item: the inputs hold text, the switch holds a boolean. */
export function toFormValues(item) {
  return {
    purchasePrice: item.purchasePrice != null ? item.purchasePrice.toFixed(2) : '',
    purchaseDate: item.purchaseDate ?? '',
    openForTrade: Boolean(item.openForTrade),
  };
}

function isRealDate(text) {
  if (!DATE_PATTERN.test(text)) return false;
  const date = new Date(`${text}T00:00:00Z`);
  return !Number.isNaN(date.getTime()) && date.toISOString().startsWith(text);
}

/**
 * @param {{purchasePrice: string, purchaseDate: string}} values
 * @returns {Record<string, string>} One message per invalid field; empty when valid.
 */
export function validateItemForm({ purchasePrice, purchaseDate }) {
  const errors = {};
  const price = purchasePrice.trim();

  if (!price) {
    errors.purchasePrice = 'Enter the purchase price.';
  } else if (price.startsWith('-')) {
    errors.purchasePrice = 'The price cannot be negative.';
  } else if (!PRICE_PATTERN.test(price)) {
    errors.purchasePrice = 'Enter a price such as 450 or 450.50.';
  }

  if (!purchaseDate) {
    errors.purchaseDate = 'Enter the purchase date.';
  } else if (!isRealDate(purchaseDate)) {
    errors.purchaseDate = 'Enter a valid date.';
  }

  return errors;
}

/**
 * The body of `updateItem`: only the fields that differ from the saved item,
 * because the API changes only the fields that are sent (US-10).
 */
export function changedFields(item, values) {
  const changes = {};
  const price = Number(values.purchasePrice);
  if (price !== item.purchasePrice) changes.purchasePrice = price;
  if (values.purchaseDate !== item.purchaseDate) changes.purchaseDate = values.purchaseDate;
  if (values.openForTrade !== Boolean(item.openForTrade)) {
    changes.openForTrade = values.openForTrade;
  }
  return changes;
}

/**
 * Split an error of `updateItem` into messages under the fields and a message above
 * the form. `pendingOffers` is true for the BR-18 conflict, so that the page can link
 * to My offers, where the user accepts or rejects them.
 *
 * @param {unknown} error
 * @returns {{fieldErrors: Record<string, string>, formError: string, pendingOffers: boolean}}
 */
export function describeUpdateError(error) {
  const pendingOffers =
    error instanceof ApiError && error.status === 409 && error.code === 'ITEM_HAS_PENDING_OFFERS';
  return { ...splitFieldErrors(error, ITEM_FIELDS), pendingOffers };
}

/**
 * Today's local date as YYYY-MM-DD for checking that a purchase date is not in the future.
 */
export function todayIsoDate() {
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, '0');
  const day = String(now.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}

/**
 * Validate the Add Item form (`NewCollectionItem` in api/openapi.yaml).
 *
 * @param {{modelId: number|null, purchasePrice: string, purchaseDate: string}} values
 * @returns {Record<string, string>}
 */
export function validateNewItemForm({ modelId, purchasePrice, purchaseDate }) {
  const errors = validateItemForm({ purchasePrice, purchaseDate });
  if (!modelId) {
    errors.modelId = 'Select a model from the catalogue.';
  }
  if (!errors.purchaseDate && purchaseDate > todayIsoDate()) {
    errors.purchaseDate = 'Purchase date cannot be in the future.';
  }
  return errors;
}

/**
 * Split an error of `addItem` into messages under the fields and a message above the form.
 *
 * @param {unknown} error
 * @returns {{fieldErrors: Record<string, string>, formError: string}}
 */
export function describeCreateError(error) {
  return splitFieldErrors(error, NEW_ITEM_FIELDS);
}

const PAGE_SIZE = 50;

/**
 * Find one item of the user. The API has no `GET /items/{itemId}`, so the user's
 * collection is read page by page (at most 50 items a page) until the item is found.
 *
 * @returns {Promise<object|null>} The item, or null when the user has no such item.
 */
export async function findMyItem(username, itemId) {
  const id = Number(itemId);
  for (let offset = 0; ; offset += PAGE_SIZE) {
    const page = await apiClient.listUserItems(username, { limit: PAGE_SIZE, offset });
    const item = page.find((candidate) => candidate.id === id);
    if (item) return item;
    if (page.length < PAGE_SIZE) return null;
  }
}
