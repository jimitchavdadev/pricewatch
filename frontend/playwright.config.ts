import { defineConfig } from '@playwright/test';

const executablePath = process.env.CHROME_BIN || undefined;

export default defineConfig({
  testDir: './e2e',
  timeout: 30000,
  use: {
    baseURL: process.env.PLAYWRIGHT_BASE_URL || 'http://127.0.0.1:13207',
    headless: true,
    ...(executablePath ? { launchOptions: { executablePath } } : {}),
  },
});
