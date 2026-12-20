import { test, expect } from '@playwright/test';

test('PriceWatch dashboard loads regional prices, outliers, and ingests normalized feed', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'PriceWatch' })).toBeVisible();
  await expect(page.getByText('Regional Price Comparison')).toBeVisible();
  await expect(page.getByText('Flagged Price Outliers')).toBeVisible();

  await page.getByRole('button', { name: 'Submit & Normalize' }).click();
  await expect(page.getByText('Price observation ingested and normalized.')).toBeVisible();
});
