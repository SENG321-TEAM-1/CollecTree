import { expect, test } from '@playwright/test';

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
  await page.getByLabel('Username').fill(user.username);
  await page.getByLabel('Email').fill(user.email);
  await page.getByLabel('Password').fill(user.password);
  await page.getByRole('button', { name: /register|create account|sign up/i }).click();
  await expect(page).not.toHaveURL(/\/register$/);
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

    await test.step('Receiver adds an item to their collection', async () => {
      await receiverPage.goto('/items/new');
      await receiverPage.locator('select, input[name="modelId"], .model-option').first().waitFor();
      const firstModel = receiverPage.locator('.model-option').first();
      if (await firstModel.count()) {
        await firstModel.click();
      }
      const priceInput = receiverPage.getByLabel(/purchase price/i);
      if (await priceInput.count()) {
        await priceInput.fill('500.00');
      }
      await receiverPage.getByRole('button', { name: /add item|save/i }).click();
      await expect(receiverPage).toHaveURL(/\/collection$/);

      const editHref = await receiverPage
        .getByRole('link', { name: 'Edit item' })
        .first()
        .getAttribute('href');
      const match = editHref && editHref.match(/\/items\/(\d+)\/edit/);
      expect(match, 'expected created item id in edit link').not.toBeNull();
      targetItemId = match[1];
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
