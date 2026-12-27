import { defineConfig } from '@playwright/test';
import path from 'path';

const LAB_ROOT = path.resolve(__dirname, '../..');
const AUTH_FILE = path.join(__dirname, '.auth', 'manager.json');

export default defineConfig({
  testDir: './tests',
  globalSetup: require.resolve('./global-setup'),
  timeout: 30_000,
  retries: process.env.CI ? 2 : 0,
  reporter: [
    ['list'],
    ['html', { outputFolder: path.join(LAB_ROOT, 'reports', 'playwright-html'), open: 'never' }],
  ],
  use: {
    baseURL: 'http://127.0.0.1:18085',
    ...(process.env.CI ? {} : { channel: 'chrome' }),
    headless: true,
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  },
  projects: [
    {
      name: 'setup',
      testMatch: /.*\.setup\.ts/,
    },
    {
      name: 'chromium',
      dependencies: ['setup'],
      use: {
        storageState: AUTH_FILE,
      },
    },
  ],
});
