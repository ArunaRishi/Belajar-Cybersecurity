import { test, expect } from '@playwright/test';

test('E2E Order: Buat order lalu Approve langsung tanpa login ulang', async ({ page }) => {
  await page.goto('/orders/new');
  await page.getByTestId('select-sku').selectOption('INV-MN-002');
  await page.getByTestId('input-qty').fill('1');
  await page.getByTestId('input-note').fill('Latihan Playwright mandiri');
  await page.getByRole('button', { name: 'Ajukan Order' }).click();

  await expect(page.getByTestId('alert')).toContainText('Order berhasil diajukan');
  const orderId = (await page.getByTestId('created-order-id').textContent())?.trim();

  await page.goto(`/orders/${orderId}`);
  await expect(page.getByTestId('order-status-badge')).toHaveText('PENDING');
  await page.getByRole('button', { name: 'Setujui Order' }).click();
  await expect(page.getByTestId('order-status-badge')).toHaveText('APPROVED');
});

test('API Mocking: Palsukan HTTP 500 untuk uji pesan error UI', async ({ page }) => {
  await page.route('**/api/items', async (route) => {
    if (route.request().method() === 'POST') {
      await route.fulfill({
        status: 500,
        contentType: 'application/json',
        body: JSON.stringify({ error: 'Simulasi server sibuk 500' }),
      });
      return;
    }
    await route.continue();
  });

  await page.goto('/items/new');
  await page.getByTestId('input-nama').fill('Printer Uji Mock');
  await page.getByTestId('input-sku').fill('INV-MOCK-500');
  await page.getByTestId('input-stok').fill('3');
  await page.getByTestId('btn-simpan').click();

  await expect(page.getByTestId('alert')).toContainText('Simulasi server sibuk 500');
});
