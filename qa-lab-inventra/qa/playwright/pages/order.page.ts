import { Page, expect } from '@playwright/test';

export class OrderPage {
  constructor(private readonly page: Page) {}

  async createOrder(sku: string, qty: number, note: string): Promise<string> {
    await this.page.goto('/orders/new');
    await this.page.getByTestId('select-sku').selectOption(sku);
    await this.page.getByTestId('input-qty').fill(String(qty));
    await this.page.getByTestId('input-note').fill(note);
    await this.page.getByRole('button', { name: 'Ajukan Order' }).click();

    await expect(this.page.getByTestId('alert')).toContainText('Order berhasil diajukan');
    const orderId = (await this.page.getByTestId('created-order-id').textContent())?.trim() || '';
    expect(orderId).toMatch(/^\d+$/);
    return orderId;
  }

  async approveOrder(orderId: string) {
    await this.page.goto(`/orders/${orderId}`);
    await expect(this.page.getByTestId('order-status-badge')).toHaveText('PENDING');
    await this.page.getByRole('button', { name: 'Setujui Order' }).click();
    await expect(this.page.getByTestId('order-status-badge')).toHaveText('APPROVED');
  }
}
