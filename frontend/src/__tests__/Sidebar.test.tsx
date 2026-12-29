import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import React from 'react';
import { fireEvent, render, screen, within } from '@testing-library/react';
import { ClientLayout } from '@/components/ClientLayout';
import { ThemeProvider } from '@/components/ThemeProvider';

const mocks = vi.hoisted(() => ({
  pathname: '/',
  viewportWidth: 1280,
  push: vi.fn(),
  logout: vi.fn(),
  removeAuthToken: vi.fn(),
  isAuthenticated: false,
  user: null as { name?: string; email?: string; picture?: string } | null,
}));

vi.mock('next/navigation', () => ({
  usePathname: () => mocks.pathname,
  useRouter: () => ({ push: mocks.push }),
}));

vi.mock('@auth0/auth0-react', () => ({
  useAuth0: () => ({
    user: mocks.user,
    isAuthenticated: mocks.isAuthenticated,
    logout: mocks.logout,
  }),
}));

vi.mock('@/lib/api', () => ({ removeAuthToken: mocks.removeAuthToken }));

function renderShell() {
  return render(
    <ThemeProvider>
      <ClientLayout><div>Shell test page</div></ClientLayout>
    </ThemeProvider>
  );
}

describe('Hairline Sidebar integration', () => {
  beforeEach(() => {
    mocks.pathname = '/';
    mocks.viewportWidth = 1280;
    mocks.push.mockReset();
    mocks.logout.mockReset();
    mocks.removeAuthToken.mockReset();
    mocks.isAuthenticated = false;
    mocks.user = null;
    localStorage.clear();

    class TestResizeObserver {
      private callback: ResizeObserverCallback;
      constructor(callback: ResizeObserverCallback) { this.callback = callback; }
      observe(target: Element) {
        const width = mocks.viewportWidth;
        const rect = { width, height: 800, top: 0, right: width, bottom: 800, left: 0, x: 0, y: 0, toJSON: () => ({}) };
        this.callback([{ target, contentRect: rect } as ResizeObserverEntry], this as unknown as ResizeObserver);
      }
      unobserve() {}
      disconnect() {}
    }
    vi.stubGlobal('ResizeObserver', TestResizeObserver);
  });

  afterEach(() => vi.unstubAllGlobals());

  it('retains the Greenline brand, route destinations, and exact active route', () => {
    mocks.pathname = '/investments/holdings';
    renderShell();

    expect(screen.getAllByRole('link', { name: /greenline/i }).length).toBeGreaterThan(0);
    const nav = screen.getByRole('navigation', { name: 'Main' });
    expect(within(nav).getByRole('link', { name: 'Home' })).toHaveAttribute('href', '/');
    expect(within(nav).getByRole('link', { name: 'Portfolio' })).toHaveAttribute('href', '/investments');
    expect(within(nav).getByRole('link', { name: 'Holdings' })).toHaveAttribute('aria-current', 'page');
    expect(within(nav).getByRole('link', { name: 'Trades' })).toHaveAttribute('href', '/investments/transactions');
    expect(within(nav).getByRole('link', { name: 'Bank transactions' })).toHaveAttribute('href', '/cashflow/bank-transactions');
    expect(within(nav).getByRole('link', { name: 'Accounts' })).toHaveAttribute('href', '/accounts');
  });

  it('keeps the desktop sidebar fixed at 256px without collapse or resize controls', () => {
    renderShell();
    const sidebar = document.querySelector('aside');
    expect(sidebar).toHaveStyle({ width: '256px' });
    expect(sidebar).toHaveClass('lg:sticky', 'lg:top-0', 'lg:h-dvh');
    expect(screen.queryByRole('separator', { name: 'Resize sidebar' })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /collapse sidebar/i })).not.toBeInTheDocument();
  });

  it('keeps Settings in navigation and exposes theme modes and local logout in the account menu', () => {
    renderShell();
    expect(screen.getByRole('link', { name: 'Settings' })).toHaveAttribute('href', '/settings');

    fireEvent.click(screen.getByRole('button', { name: /Account: Admin/i }));
    fireEvent.click(screen.getByRole('menuitemcheckbox', { name: 'Dark mode' }));
    expect(localStorage.getItem('greenline_theme')).toBe('dark');
    expect(screen.getByRole('menuitemcheckbox', { name: 'System mode' })).toBeInTheDocument();

    fireEvent.click(screen.getByRole('menuitem', { name: 'Log out' }));
    expect(mocks.removeAuthToken).toHaveBeenCalledOnce();
    expect(mocks.push).toHaveBeenCalledWith('/login');
  });

  it('preserves Auth0 logout from the Hairline account menu', () => {
    mocks.isAuthenticated = true;
    mocks.user = { name: 'Jayam Patel', email: 'jayam@example.com' };
    renderShell();
    fireEvent.click(screen.getByRole('button', { name: /Account: Jayam Patel/i }));
    fireEvent.click(screen.getByRole('menuitem', { name: 'Log out' }));

    expect(mocks.removeAuthToken).toHaveBeenCalledOnce();
    expect(mocks.logout).toHaveBeenCalledWith({
      logoutParams: { returnTo: window.location.origin },
    });
    expect(mocks.push).not.toHaveBeenCalled();
  });

  it('opens the Hairline mobile modal and restores focus after Escape', () => {
    mocks.viewportWidth = 390;
    renderShell();
    const trigger = screen.getByRole('button', { name: 'Open sidebar' });
    fireEvent.click(trigger);

    const dialog = screen.getByRole('dialog', { name: 'Main navigation' });
    expect(dialog).toHaveAttribute('aria-modal', 'true');
    expect(trigger).toHaveAttribute('aria-expanded', 'true');
    expect(document.querySelector('main')?.closest('[inert]')).toBeInTheDocument();

    fireEvent.keyDown(dialog, { key: 'Escape' });
    expect(dialog).not.toHaveAttribute('aria-modal', 'true');
    expect(dialog.parentElement?.closest('aside')).toHaveAttribute('inert');
    expect(trigger).toHaveAttribute('aria-expanded', 'false');
    expect(trigger).toHaveFocus();
  });

  it('closes the mobile drawer from its scrim or a selected route', () => {
    mocks.viewportWidth = 390;
    const { container } = renderShell();
    const trigger = screen.getByRole('button', { name: 'Open sidebar' });
    fireEvent.click(trigger);
    const dialog = screen.getByRole('dialog', { name: 'Main navigation' });
    const scrim = container.querySelector('[aria-hidden="true"].absolute.inset-0');
    expect(scrim).not.toBeNull();
    fireEvent.click(scrim!);
    expect(dialog).not.toHaveAttribute('aria-modal', 'true');
    expect(trigger).toHaveFocus();

    fireEvent.click(trigger);
    const reopened = screen.getByRole('dialog', { name: 'Main navigation' });
    fireEvent.click(within(reopened).getByRole('link', { name: 'Portfolio' }));
    expect(reopened).not.toHaveAttribute('aria-modal', 'true');
    expect(trigger).toHaveFocus();
  });
});
