import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import * as auth0 from '@auth0/auth0-react';
import { apiFetch, getAuthToken, setAuthToken, removeAuthToken, setTokenGetter } from '@/lib/api';
import { AuthProvider } from '@/components/AuthProvider';
import LoginPage from '@/app/login/page';
import { Sidebar } from '@/components/Sidebar';
import { ThemeProvider } from '@/components/ThemeProvider';

const mockPush = vi.fn();
vi.mock('next/navigation', () => ({
  useRouter: () => ({
    push: mockPush,
  }),
  usePathname: () => '/',
}));

describe('Auth0 & API Client Integration', () => {
  const mockLoginWithRedirect = vi.fn();
  const mockLogout = vi.fn();
  const mockGetAccessTokenSilently = vi.fn().mockResolvedValue('mock-auth0-access-token');

  beforeEach(() => {
    process.env.NEXT_PUBLIC_AUTH0_ENABLED = 'true';
    vi.clearAllMocks();
    removeAuthToken();
    setTokenGetter(null);

    // Default authenticated mock
    vi.spyOn(auth0, 'useAuth0').mockReturnValue({
      isAuthenticated: true,
      isLoading: false,
      user: {
        sub: 'auth0|test_user',
        email: 'test@example.com',
        name: 'Test User',
        picture: 'https://example.com/avatar.png',
      },
      loginWithRedirect: mockLoginWithRedirect,
      logout: mockLogout,
      getAccessTokenSilently: mockGetAccessTokenSilently,
      getIdTokenClaims: vi.fn(),
      loginWithPopup: vi.fn(),
      handleRedirectCallback: vi.fn(),
    } as any);
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  describe('apiFetch token injection and 401 handling', () => {
    it('injects Bearer token from setAuthToken into outgoing requests', async () => {
      setAuthToken('test-sync-token-123');

      const mockFetch = vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        json: async () => ({ success: true }),
      });
      global.fetch = mockFetch;

      const result = await apiFetch('/test-endpoint');
      expect(result).toEqual({ success: true });
      expect(mockFetch).toHaveBeenCalledWith(
        expect.stringContaining('/api/v1/test-endpoint'),
        expect.objectContaining({
          headers: expect.objectContaining({
            Authorization: 'Bearer test-sync-token-123',
          }),
        })
      );
    });

    it('injects Bearer token from registered tokenGetter', async () => {
      setTokenGetter(async () => 'dynamic-auth0-jwt');

      const mockFetch = vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        json: async () => ({ data: 'ok' }),
      });
      global.fetch = mockFetch;

      const result = await apiFetch('/accounts');
      expect(result).toEqual({ data: 'ok' });
      expect(mockFetch).toHaveBeenCalledWith(
        expect.stringContaining('/api/v1/accounts'),
        expect.objectContaining({
          headers: expect.objectContaining({
            Authorization: 'Bearer dynamic-auth0-jwt',
          }),
        })
      );
    });

    it('handles 401 Unauthorized by removing token and redirecting to /login', async () => {
      setAuthToken('expired-token');

      const mockFetch = vi.fn().mockResolvedValue({
        ok: false,
        status: 401,
        json: async () => ({ detail: 'Unauthorized' }),
      });
      global.fetch = mockFetch;

      // Mock window.location
      const originalLocation = window.location;
      delete (window as any).location;
      window.location = {
        ...originalLocation,
        pathname: '/investments',
        href: 'http://localhost:3000/investments',
      } as any;

      await expect(apiFetch('/protected-resource')).rejects.toThrow('Unauthorized');
      expect(getAuthToken()).toBeNull();
      expect(window.location.href).toContain('/login');

      (window as any).location = originalLocation;
    });

    it('suppresses redirect to /login if OAuth code and state are present in URL query parameters', async () => {
      setAuthToken('temporary-token');

      const mockFetch = vi.fn().mockResolvedValue({
        ok: false,
        status: 401,
        json: async () => ({ detail: 'Unauthorized' }),
      });
      global.fetch = mockFetch;

      const originalLocation = window.location;
      delete (window as any).location;
      window.location = {
        ...originalLocation,
        pathname: '/',
        search: '?code=abc123xyz&state=state_val',
        href: 'http://localhost:3000/?code=abc123xyz&state=state_val',
      } as any;

      await expect(apiFetch('/accounts')).rejects.toThrow('Unauthorized');
      expect(window.location.href).not.toBe('/login');

      (window as any).location = originalLocation;
    });
  });

  describe('Sidebar user profile and logout', () => {
    it('displays authenticated user name, email, and avatar', () => {
      render(
        <ThemeProvider>
          <Sidebar />
        </ThemeProvider>
      );

      expect(screen.getByText('Test User')).toBeInTheDocument();
      expect(screen.getByText('test@example.com')).toBeInTheDocument();
      const avatar = screen.getByRole('img', { name: 'Test User' });
      expect(avatar.querySelector('img')).toHaveAttribute('src', 'https://example.com/avatar.png');
    });

    it('triggers Auth0 logout and clears token on logout click', () => {
      setAuthToken('active-token');

      render(
        <ThemeProvider>
          <Sidebar />
        </ThemeProvider>
      );

      fireEvent.click(screen.getByRole('button', { name: 'Account: Test User' }));
      fireEvent.click(screen.getByRole('menuitem', { name: /log out/i }));

      expect(getAuthToken()).toBeNull();
      expect(mockLogout).toHaveBeenCalledWith(
        expect.objectContaining({
          logoutParams: expect.objectContaining({
            returnTo: expect.any(String),
          }),
        })
      );
    });
  });

  describe('Login Page Auth0 flow', () => {
    it('renders Continue with Auth0 button and calls loginWithRedirect on click', () => {
      // In this test, isAuthenticated is false initially
      vi.spyOn(auth0, 'useAuth0').mockReturnValue({
        isAuthenticated: false,
        isLoading: false,
        user: undefined,
        loginWithRedirect: mockLoginWithRedirect,
        logout: mockLogout,
        getAccessTokenSilently: mockGetAccessTokenSilently,
        getIdTokenClaims: vi.fn(),
        loginWithPopup: vi.fn(),
        handleRedirectCallback: vi.fn(),
      } as any);

      render(<LoginPage />);

      const auth0Button = screen.getByRole('button', { name: /continue with auth0/i });
      expect(auth0Button).toBeInTheDocument();

      fireEvent.click(auth0Button);
      expect(mockLoginWithRedirect).toHaveBeenCalled();
    });

    it('hides Auth0 login and keeps password login when Auth0 is disabled', () => {
      const previousEnabled = process.env.NEXT_PUBLIC_AUTH0_ENABLED;
      process.env.NEXT_PUBLIC_AUTH0_ENABLED = 'false';
      vi.spyOn(auth0, 'useAuth0').mockReturnValue({
        isAuthenticated: false,
        isLoading: false,
        user: undefined,
        loginWithRedirect: mockLoginWithRedirect,
        logout: mockLogout,
        getAccessTokenSilently: mockGetAccessTokenSilently,
        getIdTokenClaims: vi.fn(),
        loginWithPopup: vi.fn(),
        handleRedirectCallback: vi.fn(),
      } as any);

      try {
        render(<LoginPage />);
        expect(screen.queryByRole('button', { name: /continue with auth0/i })).not.toBeInTheDocument();
        expect(screen.getByRole('button', { name: /sign in with password/i })).toBeInTheDocument();
      } finally {
        if (previousEnabled === undefined) delete process.env.NEXT_PUBLIC_AUTH0_ENABLED;
        else process.env.NEXT_PUBLIC_AUTH0_ENABLED = previousEnabled;
      }
    });

    it('redirects to / when already authenticated and no error param', () => {
      render(<LoginPage />);
      expect(mockPush).toHaveBeenCalledWith('/');
    });

    it('does not auto-redirect and displays error notice when error query param is present', () => {
      mockPush.mockClear();
      const originalLocation = window.location;
      delete (window as any).location;
      window.location = {
        ...originalLocation,
        pathname: '/login',
        search: '?error=session_expired',
        href: 'http://localhost:3000/login?error=session_expired',
      } as any;

      try {
        render(<LoginPage />);
        expect(mockPush).not.toHaveBeenCalled();
        expect(screen.getByText(/session unauthorized or expired/i)).toBeInTheDocument();
      } finally {
        (window as any).location = originalLocation;
      }
    });
  });

  describe('AuthProvider', () => {
    it('gracefully renders children and provides non-loading fallback context when Auth0 is not configured', () => {
      const originalDomain = process.env.NEXT_PUBLIC_AUTH0_DOMAIN;
      const originalClient = process.env.NEXT_PUBLIC_AUTH0_CLIENT_ID;

      delete process.env.NEXT_PUBLIC_AUTH0_DOMAIN;
      delete process.env.NEXT_PUBLIC_AUTH0_CLIENT_ID;

      function StatusChecker() {
        const ctx = React.useContext(auth0.Auth0Context);
        return (
          <div>
            <span data-testid="is-loading">{String(ctx.isLoading)}</span>
            <span data-testid="is-authenticated">{String(ctx.isAuthenticated)}</span>
          </div>
        );
      }

      render(
        <AuthProvider>
          <div data-testid="child-content">App Body</div>
          <StatusChecker />
        </AuthProvider>
      );

      expect(screen.getByTestId('child-content')).toHaveTextContent('App Body');
      expect(screen.getByTestId('is-loading')).toHaveTextContent('false');
      expect(screen.getByTestId('is-authenticated')).toHaveTextContent('false');

      process.env.NEXT_PUBLIC_AUTH0_DOMAIN = originalDomain;
      process.env.NEXT_PUBLIC_AUTH0_CLIENT_ID = originalClient;
    });

    it('does not initialize Auth0 when disabled even if credentials are present', () => {
      const previousEnabled = process.env.NEXT_PUBLIC_AUTH0_ENABLED;
      const previousDomain = process.env.NEXT_PUBLIC_AUTH0_DOMAIN;
      const previousClient = process.env.NEXT_PUBLIC_AUTH0_CLIENT_ID;
      process.env.NEXT_PUBLIC_AUTH0_ENABLED = 'false';
      process.env.NEXT_PUBLIC_AUTH0_DOMAIN = 'test.eu.auth0.com';
      process.env.NEXT_PUBLIC_AUTH0_CLIENT_ID = 'test-client-id';

      function StatusChecker() {
        const ctx = React.useContext(auth0.Auth0Context);
        return <span data-testid="auth-state">{String(ctx.isAuthenticated)}:{String(ctx.isLoading)}</span>;
      }

      try {
        render(<AuthProvider><StatusChecker /></AuthProvider>);
        expect(screen.getByTestId('auth-state')).toHaveTextContent('false:false');
      } finally {
        if (previousEnabled === undefined) delete process.env.NEXT_PUBLIC_AUTH0_ENABLED;
        else process.env.NEXT_PUBLIC_AUTH0_ENABLED = previousEnabled;
        if (previousDomain === undefined) delete process.env.NEXT_PUBLIC_AUTH0_DOMAIN;
        else process.env.NEXT_PUBLIC_AUTH0_DOMAIN = previousDomain;
        if (previousClient === undefined) delete process.env.NEXT_PUBLIC_AUTH0_CLIENT_ID;
        else process.env.NEXT_PUBLIC_AUTH0_CLIENT_ID = previousClient;
      }
    });

    it('registers token getter and syncs profile when configured and authenticated', async () => {
      process.env.NEXT_PUBLIC_AUTH0_DOMAIN = 'test.eu.auth0.com';
      process.env.NEXT_PUBLIC_AUTH0_CLIENT_ID = 'test-client-id';

      const mockFetch = vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        json: async () => ({ user_id: 1, email: 'test@example.com' }),
      });
      global.fetch = mockFetch;

      render(
        <AuthProvider>
          <div data-testid="protected-content">Protected Content</div>
        </AuthProvider>
      );

      await waitFor(() => {
        expect(screen.getByTestId('protected-content')).toBeInTheDocument();
      });

      await waitFor(() => {
        expect(mockFetch).toHaveBeenCalledWith(
          expect.stringContaining('/api/v1/auth/sync'),
          expect.objectContaining({
            method: 'POST',
            body: JSON.stringify({
              email: 'test@example.com',
              name: 'Test User',
              picture: 'https://example.com/avatar.png',
            }),
          })
        );
      });
    });

    it('displays authenticating loading screen when isLoading is true on protected routes', () => {
      process.env.NEXT_PUBLIC_AUTH0_DOMAIN = 'test.eu.auth0.com';
      process.env.NEXT_PUBLIC_AUTH0_CLIENT_ID = 'test-client-id';

      vi.spyOn(auth0, 'useAuth0').mockReturnValue({
        isAuthenticated: false,
        isLoading: true,
        user: undefined,
        loginWithRedirect: vi.fn(),
        logout: vi.fn(),
        getAccessTokenSilently: vi.fn(),
        getIdTokenClaims: vi.fn(),
        loginWithPopup: vi.fn(),
        handleRedirectCallback: vi.fn(),
      } as any);

      render(
        <AuthProvider>
          <div data-testid="dashboard-content">Dashboard Content</div>
        </AuthProvider>
      );

      expect(screen.getByText(/authenticating with auth0/i)).toBeInTheDocument();
      expect(screen.queryByTestId('dashboard-content')).not.toBeInTheDocument();
    });

    it('displays authenticating loading screen when OAuth code and state are present in URL search params even if isLoading is false', () => {
      process.env.NEXT_PUBLIC_AUTH0_DOMAIN = 'test.eu.auth0.com';
      process.env.NEXT_PUBLIC_AUTH0_CLIENT_ID = 'test-client-id';

      vi.spyOn(auth0, 'useAuth0').mockReturnValue({
        isAuthenticated: false,
        isLoading: false,
        user: undefined,
        loginWithRedirect: vi.fn(),
        logout: vi.fn(),
        getAccessTokenSilently: vi.fn(),
        getIdTokenClaims: vi.fn(),
        loginWithPopup: vi.fn(),
        handleRedirectCallback: vi.fn(),
      } as any);

      const originalLocation = window.location;
      delete (window as any).location;
      window.location = {
        ...originalLocation,
        pathname: '/',
        search: '?code=callback_code_123&state=callback_state_456',
        href: 'http://localhost:3000/?code=callback_code_123&state=callback_state_456',
      } as any;

      try {
        render(
          <AuthProvider>
            <div data-testid="dashboard-content">Dashboard Content</div>
          </AuthProvider>
        );

        expect(screen.getByText(/authenticating with auth0/i)).toBeInTheDocument();
        expect(screen.queryByTestId('dashboard-content')).not.toBeInTheDocument();
      } finally {
        (window as any).location = originalLocation;
      }
    });
  });
});
