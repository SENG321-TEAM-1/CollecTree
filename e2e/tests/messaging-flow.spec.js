import { test, expect } from '@playwright/test';

/*
 * Messaging flow (#190): register two users, verify empty inbox,
 * start a conversation, send a message, reply from the other user,
 * and verify the reply appears. Story US-05.
 */

async function registerUser(page, username, email, password) {
  await page.goto('/register');
  await page.getByLabel(/Username/).fill(username);
  await page.getByLabel('Email address').fill(email);
  await page.getByLabel(/Password/).fill(password);
  await page.getByRole('button', { name: 'Create account' }).click();

  await expect(page).toHaveURL(/\/collection$/);
  await expect(page.getByText(`@${username}`)).toBeVisible();
}

async function logout(page) {
  await page.getByRole('button', { name: 'Log out' }).click();
  await expect(page).toHaveURL(/\/login$/);
}

async function login(page, email, password) {
  await page.goto('/login');
  await page.getByLabel('Email').fill(email);
  await page.getByLabel('Password').fill(password);
  await page.getByRole('button', { name: 'Log in' }).click();

  await expect(page).toHaveURL(/\/collection$/);
}

test('Messaging flow: empty inbox, send message, receive and reply', async ({
  page,
}) => {
  const stamp = Date.now();
  const userA = {
    username: `msg-a-${stamp}`,
    email: `msg-a-${stamp}@example.com`,
    password: 'e2e-password-123',
  };
  const userB = {
    username: `msg-b-${stamp}`,
    email: `msg-b-${stamp}@example.com`,
    password: 'e2e-password-123',
  };

  const firstMessage = 'Hi! Is your R34 open for trade?';
  const replyMessage = 'Yes, what do you have to offer?';

  await test.step('Register two users', async () => {
    await registerUser(page, userB.username, userB.email, userB.password);
    await logout(page);
    await registerUser(page, userA.username, userA.email, userA.password);
  });

  await test.step('User A sees empty inbox', async () => {
    await page.goto('/messages');
    await expect(
      page.getByText(/No conversations yet\. Open a collector's profile/)
    ).toBeVisible();
  });

  await test.step('User A sends a message to User B', async () => {
    await page.goto(`/users/${userB.username}`);
    await page.getByRole('button', { name: 'Send message' }).click();

    await expect(page).toHaveURL(/\/messages\/\d+$/);
    await page.locator('#message-text').fill(firstMessage);
    await page.getByRole('button', { name: 'Send' }).click();

    await expect(page.getByText(firstMessage)).toBeVisible();
  });

  await test.step('User B sees the conversation and replies', async () => {
    await logout(page);
    await login(page, userB.email, userB.password);

    await page.goto('/messages');
    const convLink = page.getByRole('link', { name: new RegExp(`@${userA.username}`) });
    await expect(convLink).toBeVisible();
    await expect(convLink).toContainText(firstMessage);
    await convLink.click();

    await expect(page).toHaveURL(/\/messages\/\d+$/);
    await expect(page.getByText(firstMessage)).toBeVisible();

    await page.locator('#message-text').fill(replyMessage);
    await page.getByRole('button', { name: 'Send' }).click();
    await expect(page.getByText(replyMessage)).toBeVisible();
  });

  await test.step('User A sees User B reply in inbox and thread', async () => {
    await logout(page);
    await login(page, userA.email, userA.password);

    await page.goto('/messages');
    const convLink = page.getByRole('link', { name: new RegExp(`@${userB.username}`) });
    await expect(convLink).toBeVisible();
    await expect(convLink).toContainText(replyMessage);
    await convLink.click();

    await expect(page.getByText(firstMessage)).toBeVisible();
    await expect(page.getByText(replyMessage)).toBeVisible();
  });
});
