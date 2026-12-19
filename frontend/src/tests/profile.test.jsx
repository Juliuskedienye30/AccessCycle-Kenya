import React from 'react';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { Ctx } from '../context/AuthContext.jsx';
import AccountSecurity from '../components/AccountSecurity.jsx';
import Companion from '../components/Companion.jsx';
import AdminProfile from '../pages/admin/Profile.jsx';
import Profile from '../pages/individual/Profile.jsx';
import * as client from '../api/client.js';

const makeMe = (overrides = {}) => ({
  name: 'Amina Njeri',
  email: 'amina@example.org',
  role: 'individual',
  skills: ['Communication'],
  prefs: { language: 'en', onboarded: true },
  ...overrides,
});

function renderProfile(me = makeMe(), reload = vi.fn(), extras = null) {
  const logout = vi.fn();
  render(
    <MemoryRouter>
      <Ctx.Provider value={{ me, reload, logout }}>
        <Profile />
        {extras}
      </Ctx.Provider>
    </MemoryRouter>,
  );
  return { reload, logout };
}

afterEach(() => {
  vi.restoreAllMocks();
  window.localStorage.clear();
});

describe('profile dashboard', () => {
  it('shows real profile details and computes completeness from saved fields', () => {
    renderProfile(makeMe({ skills: [] }));

    expect(screen.getByRole('heading', { name: 'Amina Njeri' })).toBeTruthy();
    expect(screen.getAllByText('amina@example.org')).toHaveLength(2);
    expect(screen.getByRole('progressbar', { name: 'Profile completeness' }).getAttribute('aria-valuenow')).toBe('80');
  });

  it('saves the profile name through the existing profile API', async () => {
    const api = vi.spyOn(client, 'api').mockResolvedValue({});
    const reload = vi.fn();
    renderProfile(makeMe(), reload);

    fireEvent.click(screen.getByRole('button', { name: /Edit profile/ }));
    fireEvent.change(screen.getByLabelText('Full name'), { target: { value: 'Amina Wanjiku' } });
    fireEvent.click(screen.getByRole('button', { name: 'Save changes' }));

    await screen.findByText('Profile information saved.');
    expect(api).toHaveBeenCalledWith('/api/profile', { method: 'PUT', body: { name: 'Amina Wanjiku' } });
    expect(reload).toHaveBeenCalled();
  }, 15000);

  it('uploads and reloads a saved profile photo', async () => {
    const apiForm = vi.spyOn(client, 'apiForm').mockResolvedValue({});
    const reload = vi.fn().mockResolvedValue({});
    renderProfile(makeMe(), reload);

    fireEvent.change(screen.getByLabelText('Profile photo file'), {
      target: { files: [new File(['photo'], 'profile.png', { type: 'image/png' })] },
    });

    await screen.findByText('Profile photo saved.');
    expect(apiForm).toHaveBeenCalledWith('/api/profile/image', expect.any(FormData));
    expect(reload).toHaveBeenCalled();
  });

  it('filters and saves selected skills to the profile API', async () => {
    const api = vi.spyOn(client, 'api').mockResolvedValue({});
    const reload = vi.fn();
    renderProfile(makeMe(), reload);

    fireEvent.click(screen.getByRole('button', { name: 'Technology & IT' }));
    fireEvent.click(screen.getByRole('button', { name: 'Computer basics' }));
    fireEvent.click(screen.getByRole('button', { name: 'Save skills' }));

    await screen.findByText(/Skills saved/);
    expect(api).toHaveBeenCalledWith('/api/profile', {
      method: 'PUT',
      body: { skills: ['Communication', 'Computer basics'] },
    });
    expect(reload).toHaveBeenCalled();
  });

  it('persists an accessibility mode using the existing accessibility API', async () => {
    const api = vi.spyOn(client, 'api').mockResolvedValue({});
    renderProfile();

    fireEvent.click(screen.getByRole('button', { name: /Easy reading mode/ }));

    await screen.findByText('Preferences saved.');
    expect(api).toHaveBeenCalledWith('/api/accessibility', {
      method: 'PUT',
      body: { simple_language: true, large_text: true, step_by_step: true, reduce_scrolling: true },
    });
  });

  it('opens the actual AI companion from the profile card', async () => {
    renderProfile(makeMe(), vi.fn(), <Companion />);

    fireEvent.click(screen.getByRole('button', { name: /Open INUA companion/ }));

    await waitFor(() => expect(screen.getByRole('region', { name: 'INUA companion' })).toBeTruthy());
  });
});

describe('administrator profile', () => {
  it('lets an administrator save their name and upload a persistent profile photo', async () => {
    const api = vi.spyOn(client, 'api').mockResolvedValue({});
    const apiForm = vi.spyOn(client, 'apiForm').mockResolvedValue({});
    const reload = vi.fn().mockResolvedValue({});
    const me = makeMe({ name: 'Admin User', email: 'admin@example.org', role: 'admin' });
    render(
      <MemoryRouter>
        <Ctx.Provider value={{ me, reload, logout: vi.fn() }}>
          <AdminProfile />
        </Ctx.Provider>
      </MemoryRouter>,
    );

    fireEvent.change(screen.getByLabelText('Full name'), { target: { value: 'Admin Njeri' } });
    fireEvent.click(screen.getByRole('button', { name: 'Save changes' }));
    await screen.findByText('Profile information saved.');
    expect(api).toHaveBeenCalledWith('/api/profile', { method: 'PUT', body: { name: 'Admin Njeri' } });

    fireEvent.change(screen.getByLabelText('Profile photo file'), {
      target: { files: [new File(['photo'], 'admin.png', { type: 'image/png' })] },
    });
    await screen.findByText('Profile photo saved.');
    expect(apiForm).toHaveBeenCalledWith('/api/profile/image', expect.any(FormData));
    expect(reload).toHaveBeenCalled();
  });
});

describe('account security controls', () => {
  it('shows and hides password fields and supports cancelling account deletion', () => {
    const me = makeMe();
    render(
      <MemoryRouter>
        <Ctx.Provider value={{ me, reload: vi.fn(), logout: vi.fn() }}>
          <AccountSecurity />
        </Ctx.Provider>
      </MemoryRouter>,
    );

    fireEvent.click(screen.getByText('Change password'));
    const password = screen.getByLabelText('Current password');
    expect(password.getAttribute('type')).toBe('password');
    fireEvent.click(screen.getByRole('button', { name: 'Show current password' }));
    expect(password.getAttribute('type')).toBe('text');

    fireEvent.click(screen.getByRole('button', { name: /Delete my account/ }));
    expect(screen.getByRole('group', { name: 'Delete your account?' })).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }));
    expect(screen.queryByRole('group', { name: 'Delete your account?' })).toBeNull();
  });

  it('updates the password through the existing authentication API', async () => {
    const api = vi.spyOn(client, 'api').mockResolvedValue({ token: 'updated-token' });
    render(
      <MemoryRouter>
        <Ctx.Provider value={{ me: makeMe(), reload: vi.fn(), logout: vi.fn() }}>
          <AccountSecurity />
        </Ctx.Provider>
      </MemoryRouter>,
    );

    fireEvent.click(screen.getByText('Change password'));
    fireEvent.change(screen.getByLabelText('Current password'), { target: { value: 'old-password' } });
    fireEvent.change(screen.getByLabelText('New password (10+ characters)'), { target: { value: 'new-password-123' } });
    fireEvent.click(screen.getByRole('button', { name: 'Update password' }));

    await screen.findByText(/Password changed/);
    expect(api).toHaveBeenCalledWith('/api/auth/change-password', {
      method: 'POST',
      body: { current_password: 'old-password', new_password: 'new-password-123' },
    });
  });

  it('signs out across devices through the existing authentication API', async () => {
    const api = vi.spyOn(client, 'api').mockResolvedValue({ ok: true });
    const logout = vi.fn();
    render(
      <MemoryRouter>
        <Ctx.Provider value={{ me: makeMe(), reload: vi.fn(), logout }}>
          <AccountSecurity />
        </Ctx.Provider>
      </MemoryRouter>,
    );

    fireEvent.click(screen.getByRole('button', { name: /Sign out on all devices/ }));

    await waitFor(() => expect(logout).toHaveBeenCalled());
    expect(api).toHaveBeenCalledWith('/api/auth/logout-all', { method: 'POST' });
  });

  it('requires password confirmation before deleting an account', async () => {
    const api = vi.spyOn(client, 'api').mockResolvedValue({ ok: true });
    const logout = vi.fn();
    render(
      <MemoryRouter>
        <Ctx.Provider value={{ me: makeMe(), reload: vi.fn(), logout }}>
          <AccountSecurity />
        </Ctx.Provider>
      </MemoryRouter>,
    );

    fireEvent.click(screen.getByRole('button', { name: /Delete my account/ }));
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'correct-password' } });
    fireEvent.click(screen.getByRole('button', { name: 'Delete permanently' }));

    await waitFor(() => expect(logout).toHaveBeenCalled());
    expect(api).toHaveBeenCalledWith('/api/profile', {
      method: 'DELETE',
      body: { password: 'correct-password' },
    });
  });
});
