import { test, expect } from '@playwright/test';

/*
 * Public profile flow (#190): register two users, verify public profile page
 * renders filter controls (#public-filter-brand, #public-filter-scale,
 * #public-filter-series), verify "Send message" is visible to other users
 * and hidden on the owner's own profile. Story US-04.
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

test('Public profile flow: view profile, check filters, Send message visibility', async ({
  page,
}) => {
  const stamp = Date.now();
  const owner = {
    username: `prof-o-${stamp}`,
    email: `prof-o-${stamp}@example.com`,
    password: 'e2e-password-123',
  };
  const viewer = {
    username: `prof-v-${stamp}`,
    email: `prof-v-${stamp}@example.com`,
    password: 'e2e-password-123',
  };

  await test.step('Register owner and viewer users', async () => {
    await registerUser(page, owner.username, owner.email, owner.password);
    await logout(page);
    await registerUser(page, viewer.username, viewer.email, viewer.password);
  });

  await test.step('Viewer sees owner public profile, filters, and Send message button', async () => {
    await page.goto(`/users/${owner.username}`);

    await expect(page.getByText(`@${owner.username}`)).toBeVisible();
    await expect(page.getByRole('button', { name: 'Send message' })).toBeVisible();

    await expect(page.locator('#public-filter-brand')).toBeVisible();
    await expect(page.locator('#public-filter-scale')).toBeVisible();
    await expect(page.locator('#public-filter-series')).toBeVisible();
  });

  await test.step('Owner does not see Send message button on own profile', async () => {
    await logout(page);
    await login(page, owner.email, owner.password);

    await page.goto(`/users/${owner.username}`);
    await expect(page.getByText(`@${owner.username}`)).toBeVisible();
    await expect(page.getByRole('button', { name: 'Send message' })).toHaveCount(0);
  });
});
