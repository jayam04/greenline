import { describe, it, expect, vi, beforeEach } from 'vitest';
import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import SettingsPage from '@/app/settings/page';
import * as api from '@/lib/api';

vi.mock('next/navigation', () => ({
  useRouter: () => ({
    push: vi.fn(),
  }),
}));

vi.mock('@/lib/api', () => ({
  apiFetch: vi.fn(),
  removeAuthToken: vi.fn(),
}));

const mockSettings = {
  link_brokerage_with_bank: false,
  master_currency: "EUR",
  fiscal_year_start: "01-01",
};

const mockBackupConfig = {
  database_file: "investments.db",
  data_dir: "/data",
  active_db_path: "/data/investments.db",
  autobackup_enabled: true,
  autobackup_interval_hours: 24,
  autobackup_max_copies: 10,
  last_backup_timestamp: "2026-08-30T12:00:00Z",
  next_backup_timestamp: "2026-08-31T12:00:00Z",
  is_overdue: false,
  total_backups_count: 2,
};

const mockBackupList = {
  total_count: 2,
  backups: [
    {
      filename: "greenline_backup_manual_2026-08-30_100000.db",
      filepath: "/data/backups/greenline_backup_manual_2026-08-30_100000.db",
      size_bytes: 45056,
      size_formatted: "44.0 KB",
      created_at: "2026-08-30T10:00:00Z",
      kind: "manual",
      note: "Manual snapshot",
    },
    {
      filename: "greenline_backup_auto_2026-08-29_000000.db",
      filepath: "/data/backups/greenline_backup_auto_2026-08-29_000000.db",
      size_bytes: 45056,
      size_formatted: "44.0 KB",
      created_at: "2026-08-29T00:00:00Z",
      kind: "auto",
      note: null,
    },
  ],
};

describe('SettingsPage Backups Management (Layer 3A)', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders active database file name, auto-backup settings, and backup history', async () => {
    (api.apiFetch as any).mockImplementation(async (endpoint: string) => {
      if (endpoint === '/settings') return mockSettings;
      if (endpoint === '/backup/config') return mockBackupConfig;
      if (endpoint === '/backup/list') return mockBackupList;
      return {};
    });

    render(<SettingsPage />);

    expect(screen.getByText('Settings')).toBeInTheDocument();

    const dataTab = screen.getByRole('button', { name: /Data & API/i });
    fireEvent.click(dataTab);

    await waitFor(() => {
      expect(screen.getByText('investments.db')).toBeInTheDocument();
      expect(screen.getByText(/Database & Auto-Backup Management/i)).toBeInTheDocument();
    });

    // Check backup files are listed in table
    expect(screen.getByText('greenline_backup_manual_2026-08-30_100000.db')).toBeInTheDocument();
    expect(screen.getByText('greenline_backup_auto_2026-08-29_000000.db')).toBeInTheDocument();
  });

  it('triggers manual backup creation when Backup Now button is clicked', async () => {
    (api.apiFetch as any).mockImplementation(async (endpoint: string, options?: any) => {
      if (endpoint === '/settings') return mockSettings;
      if (endpoint === '/backup/config') return mockBackupConfig;
      if (endpoint === '/backup/list') return mockBackupList;
      if (endpoint === '/backup/create' && options?.method === 'POST') {
        return {
          filename: "greenline_backup_manual_2026-08-30_140000.db",
          size_formatted: "44.0 KB",
          created_at: "2026-08-30T14:00:00Z",
          kind: "manual",
        };
      }
      return {};
    });

    render(<SettingsPage />);

    const dataTab = screen.getByRole('button', { name: /Data & API/i });
    fireEvent.click(dataTab);

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Backup Now/i })).toBeInTheDocument();
    });

    const backupBtn = screen.getByRole('button', { name: /Backup Now/i });
    fireEvent.click(backupBtn);

    await waitFor(() => {
      expect(api.apiFetch).toHaveBeenCalledWith('/backup/create', {
        method: 'POST',
        body: JSON.stringify({ note: 'Manual Snapshot' }),
      });
    });
  });

  it('updates auto-backup interval setting when dropdown is changed', async () => {
    (api.apiFetch as any).mockImplementation(async (endpoint: string) => {
      if (endpoint === '/settings') return mockSettings;
      if (endpoint === '/backup/config') return mockBackupConfig;
      if (endpoint === '/backup/list') return mockBackupList;
      return {};
    });

    render(<SettingsPage />);

    const dataTab = screen.getByRole('button', { name: /Data & API/i });
    fireEvent.click(dataTab);

    await waitFor(() => {
      expect(screen.getByText('Daily (24 Hours)')).toBeInTheDocument();
    });

    // Find the select for backup interval
    const intervalSelect = screen.getByDisplayValue('Daily (24 Hours)');
    fireEvent.change(intervalSelect, { target: { value: '12' } });

    await waitFor(() => {
      expect(api.apiFetch).toHaveBeenCalledWith('/backup/config', {
        method: 'PUT',
        body: JSON.stringify({ autobackup_interval_hours: 12 }),
      });
    });
  });

  it('shows MCP usage history and loads additional entries', async () => {
    (api.apiFetch as any).mockImplementation(async (endpoint: string) => {
      if (endpoint === '/settings') return mockSettings;
      if (endpoint === '/backup/config') return mockBackupConfig;
      if (endpoint === '/backup/list') return mockBackupList;
      if (endpoint === '/auth/api-keys') return [];
      if (endpoint === '/auth/mcp-usage?limit=25&offset=0') {
        return {
          items: [{ log_id: 1, tool_name: 'read_cashflows', status_code: 200, duration_ms: 12, created_at: '2026-08-30T10:00:00Z' }],
          total_count: 2,
          next_offset: 1,
        };
      }
      if (endpoint === '/auth/mcp-usage?limit=25&offset=1') {
        return {
          items: [{ log_id: 2, tool_name: 'mutate_cashflows', status_code: 500, duration_ms: 24, created_at: '2026-08-30T11:00:00Z' }],
          total_count: 2,
          next_offset: null,
        };
      }
      return {};
    });

    render(<SettingsPage />);

    await waitFor(() => expect(screen.getByText('read_cashflows')).toBeInTheDocument());
    fireEvent.click(screen.getByRole('button', { name: 'Load more' }));
    await waitFor(() => expect(screen.getByText('mutate_cashflows')).toBeInTheDocument());
    expect(api.apiFetch).toHaveBeenCalledWith('/auth/mcp-usage?limit=25&offset=1');
  });
});
