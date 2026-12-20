/**
 * Helpers of the model price history page (US-08, screen 7 in
 * docs/design/screens/07-model-price-history.png).
 */

/**
 * Title of the page: "Brand — Name" when the link passed the model, otherwise its id.
 *
 * @param {{ brand?: string, name?: string } | null | undefined} model
 * @param {string} modelId
 */
export function priceHistoryTitle(model, modelId) {
  if (model?.brand && model?.name) {
    return `${model.brand} — ${model.name}`;
  }
  return `Model #${modelId}`;
}

/**
 * The newest price point, or null when the model has no prices yet.
 * The API returns the points from oldest to newest.
 *
 * @param {Array<{ date: string, price: number }>} points
 */
export function latestPrice(points) {
  return points.length > 0 ? points[points.length - 1] : null;
}
