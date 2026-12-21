import { expect, test } from '@playwright/test';

const MODEL_CODE = 'MGT00762';
const STAMP = Date.now();
const SENDER_1 = {
  username: `offer_s1_${STAMP}`,
  email: `offer_s1_${STAMP}@example.com`,
  password: 'Password123!',
};
const SENDER_2 = {
  username: `offer_s2_${STAMP}`,
  email: `offer_s2_${STAMP}@example.com`,
  password: 'Password123!',
};
const RECEIVER = {
  username: `offer_rc_${STAMP}`,
  email: `offer_rc_${STAMP}@example.com`,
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

test('accepting one offer cancels the competing offer on the same item', async ({ browser }) => {
  const sender1Context = await browser.newContext();
  const sender2Context = await browser.newContext();
  const receiverContext = await browser.newContext();
  const sender1Page = await sender1Context.newPage();
  const sender2Page = await sender2Context.newPage();
  const receiverPage = await receiverContext.newPage();

  let targetItemId;

  try {
    await test.step('Register receiver and two senders', async () => {
      await registerUser(receiverPage, RECEIVER);
      await registerUser(sender1Page, SENDER_1);
      await registerUser(sender2Page, SENDER_2);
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

    await test.step('Both senders submit cash offers for the same item', async () => {
      for (const [page, amount] of [
        [sender1Page, '250.00'],
        [sender2Page, '300.00'],
      ]) {
        await page.goto(`/items/${targetItemId}/offer`);
        await expect(
          page.getByText(`Make Offer for Item #${targetItemId}`),
        ).toBeVisible();

        await page.getByLabel(/Cash amount to add in TRY/i).fill(amount);
        await page.getByRole('button', { name: 'Send offer' }).click();

        await expect(page).toHaveURL(/\/offers$/);
        await expect(page.getByText('Offer sent with status Pending.')).toBeVisible();
        await expect(
          page.getByText(`Target item #${targetItemId}`),
        ).toBeVisible();
      }
    });

    await test.step('Receiver accepts first offer and second offer becomes Cancelled', async () => {
      await receiverPage.goto('/offers');
      const offer1Card = receiverPage
        .locator('article.card')
        .filter({ hasText: `From @${SENDER_1.username}` });
      await expect(offer1Card).toHaveCount(1);
      await expect(offer1Card).toContainText('Cash: 250.00 TRY');

      await offer1Card.getByRole('button', { name: 'Accept' }).click();

      await expect(
        receiverPage.getByText(
          'Offer accepted. Payment and delivery are handled by the users outside the platform.',
        ),
      ).toBeVisible();

      const offer2Card = receiverPage
        .locator('article.card')
        .filter({ hasText: `From @${SENDER_2.username}` });
      await expect(offer2Card).toContainText('Cancelled');
    });
  } finally {
    await sender1Context.close();
    await sender2Context.close();
    await receiverContext.close();
  }
});
