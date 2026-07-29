import { test, expect } from '@playwright/test';

test('has title and basic UI elements', async ({ page }) => {
  await page.goto('/');

  // Expect a title "to contain" a substring.
  await expect(page).toHaveTitle(/Agent-OS Web Studio Project/i);

  // Check for the main header
  const header = page.locator('h1');
  await expect(header).toBeVisible();
  await expect(header).toHaveText(/Agent-OS Web Studio/i);
});
