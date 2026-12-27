import fs from 'fs';
import path from 'path';
import { test as setup, expect } from '@playwright/test';

const AUTH_FILE = path.join(__dirname, '..', '.auth', 'manager.json');

setup('Login sekali sebagai Manager dan simpan storageState', async ({ page }) => {
  fs.mkdirSync(path.dirname(AUTH_FILE), { recursive: true });

  await page.goto('/login');
  await page.getByTestId('input-username').fill('qa_manager');
  await page.getByTestId('input-password').fill('ManagerLab123!');
  await page.getByTestId('btn-login').click();

  await expect(page.getByTestId('dashboard-title')).toBeVisible();
  await expect(page.getByTestId('active-role')).toHaveText('manager');

  await page.context().storageState({ path: AUTH_FILE });
});
