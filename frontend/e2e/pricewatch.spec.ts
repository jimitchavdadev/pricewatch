import { expect, test } from '@playwright/test';

test.describe('PriceWatch E2E Verification', () => {
  test('full auth, region filter, ingest, outlier scan, persistence, and responsive flow', async ({ page }) => {
    const pageErrors: string[] = [];
    page.on('pageerror', (err) => pageErrors.push(err.message));

    await page.setViewportSize({ width: 1280, height: 800 });
    await page.goto('/', { waitUntil: 'networkidle' });

    await expect(page.getByRole('heading', { name: 'PriceWatch' })).toBeVisible();
    await expect(page.locator('svg[aria-label="Regional Price Comparison Chart"]')).toBeVisible();
    await expect(page.getByRole('heading', { name: 'Recent Observations' })).toBeVisible();

    // Region filter updates Export CSV href
    await page.getByLabel('Filter by region').selectOption('North');
    await expect(page.getByRole('link', { name: 'Export CSV' })).toHaveAttribute(
      'href',
      /\/api\/prices\/export\.csv\?region=North$/
    );

    // Operator cannot run outlier scan; Admin can
    await page.getByRole('button', { name: 'Sign In' }).click();
    await page.fill('#login-username', 'operator');
    await page.fill('#login-password', 'wrongpass');
    await page.locator('form button[type="submit"]').first().click();
    await expect(page.locator('[role="alert"]')).toContainText('Invalid username or password');

    await page.fill('#login-password', 'OperatorPass123!');
    await page.locator('form button[type="submit"]').first().click();
    await expect(page.getByText('operator (OPERATOR)', { exact: true })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Run Outlier Scan' })).toBeDisabled();

    // Ingest price feed as operator
    await page.fill('#ingest-name', 'Audit Test Basmati Rice');
    await page.fill('#ingest-price', '1.95');
    await page.selectOption('#ingest-unit', '500g');
    await page.selectOption('#ingest-region', 'North');
    await page.selectOption('#ingest-source-type', 'wholesale');
    await page.getByRole('button', { name: 'Submit & Normalize' }).click();
    await expect(page.locator('[role="status"]')).toContainText('ingested and normalized', { timeout: 15000 });

    // Reload and verify persistence
    await page.reload({ waitUntil: 'networkidle' });
    await expect(page.getByText('Audit Test Basmati Rice').first()).toBeVisible();

    // Switch to Admin and run outlier scan
    await page.getByRole('button', { name: 'Sign Out' }).click();
    await page.getByRole('button', { name: 'Sign In' }).click();
    await page.fill('#login-username', 'admin');
    await page.fill('#login-password', 'AdminPass123!');
    await page.locator('form button[type="submit"]').first().click();
    await expect(page.getByText('admin (ADMIN)', { exact: true })).toBeVisible();
    await page.getByRole('button', { name: 'Run Outlier Scan' }).click();
    await expect(page.locator('[role="status"]')).toContainText('Checked', { timeout: 15000 });

    // Responsive checks
    for (const [name, w, h] of [
      ['desktop', 1280, 800],
      ['tablet', 768, 1024],
      ['mobile', 375, 812]
    ] as const) {
      await page.setViewportSize({ width: w, height: h });
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
      expect(overflow, `Horizontal overflow at ${name}`).toBe(false);
      await page.screenshot({ path: `../test-results/e2e_${name}.png`, fullPage: true });
    }

    expect(pageErrors).toEqual([]);
  });
});
