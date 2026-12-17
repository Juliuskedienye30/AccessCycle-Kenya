import React, { useState } from 'react';
import { Eye, EyeOff, KeyRound, LogOut, ShieldCheck, Trash2 } from 'lucide-react';
import { api, setToken } from '../api/client.js';
import { useMe } from '../context/AuthContext.jsx';

function PasswordField({ id, label, value, onChange, autoComplete, minLength, visible, onToggle, required = true }) {
  return (
    <div className="profile-password-field">
      <label htmlFor={id}>{label}</label>
      <div className="profile-password-control">
        <input
          id={id}
          type={visible ? 'text' : 'password'}
          autoComplete={autoComplete}
          minLength={minLength}
          required={required}
          value={value}
          onChange={(event) => onChange(event.target.value)}
        />
        <button
          type="button"
          className="profile-password-toggle"
          aria-label={`${visible ? 'Hide' : 'Show'} ${label.toLowerCase()}`}
          aria-pressed={visible}
          onClick={onToggle}
        >
          {visible ? <EyeOff size={17} aria-hidden="true" /> : <Eye size={17} aria-hidden="true" />}
        </button>
      </div>
    </div>
  );
}

export default function AccountSecurity() {
  const { logout } = useMe();
  const [current, setCurrent] = useState('');
  const [next, setNext] = useState('');
  const [deletePassword, setDeletePassword] = useState('');
  const [showCurrent, setShowCurrent] = useState(false);
  const [showNext, setShowNext] = useState(false);
  const [showDelete, setShowDelete] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [busy, setBusy] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  async function changePassword(event) {
    event.preventDefault();
    setBusy('password');
    setMessage('');
    setError('');
    try {
      const result = await api('/api/auth/change-password', {
        method: 'POST',
        body: { current_password: current, new_password: next },
      });
      setToken(result.token);
      setCurrent('');
      setNext('');
      setMessage('Password changed. Your other devices were signed out.');
    } catch (saveError) {
      setError(saveError.message);
    } finally {
      setBusy('');
    }
  }

  async function signOutEverywhere() {
    setBusy('logout');
    setError('');
    setMessage('');
    try {
      await api('/api/auth/logout-all', { method: 'POST' });
      logout();
    } catch (saveError) {
      setError(saveError.message);
      setBusy('');
    }
  }

  async function deleteAccount(event) {
    event.preventDefault();
    setBusy('delete');
    setError('');
    try {
      await api('/api/profile', { method: 'DELETE', body: { password: deletePassword } });
      logout();
    } catch (saveError) {
      setError(saveError.message);
      setBusy('');
    }
  }

  return (
    <section className="profile-card profile-security" aria-labelledby="security-heading">
      <div className="profile-section-heading">
        <span className="profile-icon-tile"><ShieldCheck size={19} aria-hidden="true" /></span>
        <div>
          <h2 id="security-heading">Account security</h2>
          <p>Keep your account safe and in your control.</p>
        </div>
      </div>

      <details className="profile-security-details">
        <summary><KeyRound size={17} aria-hidden="true" /><span><strong>Change password</strong><small>Update your sign-in password</small></span></summary>
        <form onSubmit={changePassword}>
          <PasswordField
            id="current-password"
            label="Current password"
            value={current}
            onChange={setCurrent}
            autoComplete="current-password"
            visible={showCurrent}
            onToggle={() => setShowCurrent((visible) => !visible)}
          />
          <PasswordField
            id="new-password"
            label="New password (10+ characters)"
            value={next}
            onChange={setNext}
            autoComplete="new-password"
            minLength={10}
            visible={showNext}
            onToggle={() => setShowNext((visible) => !visible)}
          />
          <button className="profile-primary-button" type="submit" disabled={busy !== ''}>
            {busy === 'password' ? 'Updating…' : 'Update password'}
          </button>
        </form>
      </details>

      <button className="profile-security-action" type="button" onClick={signOutEverywhere} disabled={busy !== ''}>
        <LogOut size={17} aria-hidden="true" />
        <span><strong>Sign out on all devices</strong><small>End other active sessions</small></span>
      </button>

      {!confirmDelete ? (
        <button className="profile-delete-trigger" type="button" onClick={() => setConfirmDelete(true)}>
          <Trash2 size={17} aria-hidden="true" />
          <span><strong>Delete my account</strong><small>This action cannot be undone.</small></span>
        </button>
      ) : (
        <div className="profile-delete-confirm" role="group" aria-labelledby="delete-account-heading" aria-describedby="delete-account-copy" aria-live="polite">
          <h3 id="delete-account-heading">Delete your account?</h3>
          <p id="delete-account-copy">Your profile, skills, CV, progress and applications will be permanently removed. Enter your password to confirm.</p>
          <form onSubmit={deleteAccount}>
            <PasswordField
              id="delete-password"
              label="Password"
              value={deletePassword}
              onChange={setDeletePassword}
              autoComplete="current-password"
              visible={showDelete}
              onToggle={() => setShowDelete((visible) => !visible)}
            />
            <div className="profile-form-actions">
              <button className="profile-danger-button" type="submit" disabled={!deletePassword || busy !== ''}>
                {busy === 'delete' ? 'Deleting…' : 'Delete permanently'}
              </button>
              <button
                className="profile-quiet-button"
                type="button"
                onClick={() => { setConfirmDelete(false); setDeletePassword(''); setError(''); }}
                disabled={busy !== ''}
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      {error && <p className="profile-error" role="alert">{error}</p>}
      {message && <p className="profile-status" role="status">{message}</p>}
    </section>
  );
}
