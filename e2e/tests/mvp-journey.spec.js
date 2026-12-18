// @ts-check
const { test, expect } = require('@playwright/test');

/**
 * MVP journey (#189): register → log in → add a model → collection with market price
 * → edit the item → portfolio. Stories US-01, US-06, US-02, US-08, US-10, US-03.
 *
 * Every run creates a new user, so the tests do not depend on each other.
 */

// A catalogue model from data/seed/catalog.csv, which the backend loads at its first start.
const MODEL_CODE = 'MGT00762';

const money = new Intl.NumberFormat('en-US', {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

test('MVP journey: register, log in, add a model, see its market price, edit it, open the portfolio', async ({
  page,
}) => {
  const username = `user-${Date.now()}`;
  const email = `${username}@example.com`;
  const password = 'e2e-password-123';
  let marketPrice;

  await test.step('Register a new account', async () => {
    await page.goto('/register');
    await page.getByLabel(/Username/).fill(username);
    await page.getByLabel('Email address').fill(email);
    await page.getByLabel(/Password/).fill(password);
    await page.getByRole('button', { name: 'Create account' }).click();

    await expect(page).toHaveURL(/\/collection$/);
    await expect(page.getByText(`@${username}`)).toBeVisible();
  });

  await test.step('Log out and log in again', async () => {
    await page.getByRole('button', { name: 'Log out' }).click();
    await expect(page).toHaveURL(/\/login$/);

    await page.getByLabel('Email').fill(email);
    await page.getByLabel('Password').fill(password);
    await page.getByRole('button', { name: 'Log in' }).click();

    await expect(page).toHaveURL(/\/collection$/);
    await expect(page.getByText(`@${username}`)).toBeVisible();
    await expect(page.getByText('No items yet. Add your first model.')).toBeVisible();
  });

  await test.step('Add a model from the catalogue', async () => {
    await page.getByRole('link', { name: '+ Add item', exact: true }).click();
    await expect(page).toHaveURL(/\/collection\/new$/);

    await page.getByLabel('1. Search catalogue model').fill(MODEL_CODE);
    const option = page.getByRole('option', { name: new RegExp(MODEL_CODE) });
    await expect(option).toHaveCount(1);
    await expect(option).toContainText(/Market value: \d+\.\d{2} TRY/);

    const optionText = await option.innerText();
    marketPrice = Number(optionText.match(/Market value: (\d+\.\d{2}) TRY/)[1]);

    await option.click();
    await expect(option).toHaveAttribute('aria-selected', 'true');

    await page.getByLabel('2. Purchase price (TRY)').fill('500.00');
    await page.getByRole('button', { name: 'Add to My Collection' }).click();

    await expect(page).toHaveURL(/\/collection$/);
  });

  const card = page.locator('article.card').filter({ hasText: MODEL_CODE });

  await test.step('See the item in the collection with its market price', async () => {
    await expect(card).toHaveCount(1);
    await expect(card).toContainText('Purchase: 500.00 TRY');
    await expect(card).toContainText(`Market: ${marketPrice.toFixed(2)} TRY`);
  });

  await test.step('Edit the purchase price of the item', async () => {
    await card.getByRole('link', { name: 'Edit item' }).click();
    await expect(page).toHaveURL(/\/items\/\d+\/edit$/);

    const priceInput = page.getByLabel('Purchase price (TRY)');
    await expect(priceInput).toHaveValue('500.00');
    await priceInput.fill('450.00');
    await page.getByRole('button', { name: 'Save changes' }).click();
    await expect(page.getByText('Changes saved.')).toBeVisible();

    await page.getByRole('link', { name: 'Back to collection' }).click();
    await expect(page).toHaveURL(/\/collection$/);
    await expect(card).toContainText('Purchase: 450.00 TRY');
  });

  await test.step('See the item in the portfolio', async () => {
    await page.getByRole('link', { name: 'View portfolio' }).click();
    await expect(page).toHaveURL(/\/portfolio$/);

    const stats = page.locator('.stats-grid .card');
    await expect(stats.filter({ hasText: 'Total purchase cost' })).toContainText('450.00 TRY');
    await expect(stats.filter({ hasText: 'Total current market value' })).toContainText(
      `${money.format(marketPrice)} TRY`,
    );

    const row = page.locator('.valuation-table tbody tr').filter({ hasText: MODEL_CODE });
    await expect(row).toHaveCount(1);
    await expect(row).toContainText('450.00 TRY');
  });
});
