import { test, expect } from '@playwright/test';
import { OrderPage } from '../pages/order.page';

test.describe('Inventra Lab - Playwright Modern E2E (storageState + POM + Network Mocking)', () => {
  test('E2E Happy Path: Manager membuat lalu menyetujui order tanpa login ulang', async ({ page }) => {
    const orderPage = new OrderPage(page);
    const orderId = await orderPage.createOrder('INV-MN-002', 1, 'Uji E2E Playwright Modul 5');
    await orderPage.approveOrder(orderId);
  });

  test('API Mocking: UI menampilkan pesan error rapi saat backend mengembalikan HTTP 500', async ({ page }) => {
    // Mencegat request POST /api/items dan mensimulasikan server error 500 tanpa merusak backend asli
    await page.route('**/api/items', async (route) => {
      if (route.request().method() === 'POST') {
        await route.fulfill({
          status: 500,
          contentType: 'application/json',
          body: JSON.stringify({ error: 'Terjadi gangguan server, coba lagi' }),
        });
        return;
      }
      await route.continue();
    });

    await page.goto('/items/new');
    await page.getByTestId('input-nama').fill('Proyektor Ruang Rapat');
    await page.getByTestId('input-sku').fill('INV-PRJ-500');
    await page.getByTestId('input-stok').fill('2');
    await page.getByTestId('btn-simpan').click();

    await expect(page.getByTestId('alert')).toContainText('Terjadi gangguan server, coba lagi');
  });
});
