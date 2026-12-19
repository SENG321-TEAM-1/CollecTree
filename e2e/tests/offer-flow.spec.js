import { expect, test } from '@playwright/test';

const MODEL_CODE = 'MGT00762';
const STAMP = Date.now();
const SENDER = {
  username: `offer_sender_${STAMP}`,
  email: `offer_sender_${STAMP}@example.com`,
  password: 'Password123!',
};
const RECEIVER = {
  username: `offer_receiver_${STAMP}`,
  email: `offer_receiver_${STAMP}@example.com`,
  password: 'Password123!',
};

async function registerUser(page, user) {
  await page.goto('/register');
  await page.getByLabel(/Username/).fill(user.username);
  await page.getByLabel('Email address').fill(user.email);
  await page.getByLabel(/Password/).fill(user.password);
  await page.getByRole('button', { name: 'Create account' }).click();
  await expect(page).toHaveURL(/\/collection$/);
  await expect(page.getByText(`@${user.username}`)).toBeVisible();
}

test('sender creates a cash offer and receiver accepts it', async ({ browser }) => {
  const senderContext = await browser.newContext();
  const receiverContext = await browser.newContext();
  const senderPage = await senderContext.newPage();
  const receiverPage = await receiverContext.newPage();

  let targetItemId;

  try {
    await test.step('Register sender and receiver accounts', async () => {
      await registerUser(senderPage, SENDER);
      await registerUser(receiverPage, RECEIVER);
    });

    await test.step('Receiver adds an item and opens it for trade', async () => {
      await receiverPage.getByRole('link', { name: '+ Add item', exact: true }).click();
      await expect(receiverPage).toHaveURL(/\/collection\/new$/);

      await receiverPage.getByLabel('1. Search catalogue model').fill(MODEL_CODE);
      const option = receiverPage.getByRole('option', { name: new RegExp(MODEL_CODE) });
      await expect(option).toHaveCount(1);
      await option.click();
      await expect(option).toHaveAttribute('aria-selected', 'true');

      await receiverPage.getByLabel('2. Purchase price (TRY)').fill('500.00');
      await receiverPage.getByRole('button', { name: 'Add to My Collection' }).click();
      await expect(receiverPage).toHaveURL(/\/collection$/);

      const card = receiverPage.locator('article.card').filter({ hasText: MODEL_CODE });
      await expect(card).toHaveCount(1);
      const editHref = await card.getByRole('link', { name: 'Edit item' }).getAttribute('href');
      const match = editHref && editHref.match(/\/items\/(\d+)\/edit/);
      expect(match, 'expected created item id in edit link').not.toBeNull();
      targetItemId = match[1];

      await card.getByRole('link', { name: 'Edit item' }).click();
      await expect(receiverPage).toHaveURL(new RegExp(`/items/${targetItemId}/edit$`));
      await receiverPage.getByLabel('Open for trade').check();
      await receiverPage.getByRole('button', { name: 'Save changes' }).click();
      await expect(receiverPage.getByText('Changes saved.')).toBeVisible();
    });

    await test.step('Sender submits a cash offer for the item', async () => {
      await senderPage.goto(`/items/${targetItemId}/offer`);
      await expect(
        senderPage.getByText(`Make Offer for Item #${targetItemId}`),
      ).toBeVisible();

      await senderPage.getByLabel(/Cash amount to add in TRY/i).fill('250.00');
      await senderPage.getByRole('button', { name: 'Send offer' }).click();

      await expect(senderPage).toHaveURL(/\/offers$/);
      await expect(senderPage.getByText('Offer sent with status Pending.')).toBeVisible();
      await expect(
        senderPage.getByText(`Target item #${targetItemId}`),
      ).toBeVisible();
    });

    await test.step('Receiver sees the pending offer and accepts it', async () => {
      await receiverPage.goto('/offers');
      const card = receiverPage
        .locator('article.card')
        .filter({ hasText: `Target item #${targetItemId}` });
      await expect(card).toHaveCount(1);
      await expect(card).toContainText(`From @${SENDER.username}`);
      await expect(card).toContainText('Cash: 250.00 TRY');

      await card.getByRole('button', { name: 'Accept' }).click();

      await expect(
        receiverPage.getByText(
          'Offer accepted. Payment and delivery are handled by the users outside the platform.',
        ),
      ).toBeVisible();
    });
  } finally {
    await senderContext.close();
    await receiverContext.close();
  }
});
