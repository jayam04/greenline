import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import TransactionsPage from '@/app/(investing)/investments/transactions/page';
import * as api from '@/lib/api';

vi.mock('@/lib/api', () => ({ apiFetch: vi.fn() }));

describe('investment transaction direction indicators', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    (api.apiFetch as any).mockResolvedValue({
      items: [
        { transaction_id: 1, transaction_type: 'buy', transaction_date: '2026-11-20', quantity: 2, price_per_unit: 10, total_amount: 20, fees: 0, taxes: 0, asset_symbol: 'ABC', asset_name: 'ABC Ltd', account_name: 'Broker', account_currency: 'EUR' },
        { transaction_id: 2, transaction_type: 'sell', transaction_date: '2026-11-21', quantity: 1, price_per_unit: 12, total_amount: 12, fees: 0, taxes: 0, asset_symbol: 'ABC', asset_name: 'ABC Ltd', account_name: 'Broker', account_currency: 'EUR' },
      ],
    });
    window.IntersectionObserver = class {
      observe() {}
      disconnect() {}
      unobserve() {}
    } as any;
  });

  it('uses green down for stock received and red up for stock sold', async () => {
    render(<TransactionsPage />);

    await waitFor(() => expect(screen.getByText('Bought x2 at €10.00')).toBeInTheDocument());

    const buy = screen.getByLabelText('Stock received (buy)');
    const sell = screen.getByLabelText('Stock sold (sell)');
    expect(buy).toHaveClass('text-gain');
    expect(buy.querySelector('svg')).toHaveClass('lucide-arrow-down-left');
    expect(sell).toHaveClass('text-loss');
    expect(sell.querySelector('svg')).toHaveClass('lucide-arrow-up-right');
  });
});
