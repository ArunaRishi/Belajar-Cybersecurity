import fs from 'fs';
import { test as setup, expect } from '@playwright/test';

setup('Login 1x sebagai Manager dan simpan storageState', async ({ page }) => {
  fs.mkdirSync('.auth', { recursive: true });
  await page.goto('/login');
  await page.getByTestId('input-username').fill('qa_manager');
  await page.getByTestId('input-password').fill('ManagerLab123!');
  await page.getByTestId('btn-login').click();

  await expect(page.getByTestId('dashboard-title')).toBeVisible();
  await page.context().storageState({ path: '.auth/manager.json' });
});
