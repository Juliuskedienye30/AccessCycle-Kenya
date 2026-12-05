import React, { useState } from 'react';
import { api, setToken } from '../api/client.js';
import { useMe } from '../context/AuthContext.jsx';

/** Change password, sign out of every device, and delete the account. */
export default function AccountSecurity() {
  const { logout } = useMe();
  const [current, setCurrent] = useState('');
  const [next, setNext] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [deletePassword, setDeletePassword] = useState('');

  async function changePassword(event) {
    event.preventDefault();
    setMessage('');
    setError('');
    try {
      const result = await api('/api/auth/change-password', { method: 'POST', body: { current_password: current, new_password: next } });
      setToken(result.token); // the old token was revoked by the server
      setCurrent('');
      setNext('');
      setMessage('Password changed. Your other devices were signed out.');
    } catch (e) {
      setError(e.message);
    }
  }

  async function signOutEverywhere() {
    try {
      await api('/api/auth/logout-all', { method: 'POST' });
      logout();
    } catch (e) {
      setError(e.message);
    }
  }

  async function deleteAccount(event) {
    event.preventDefault();
    setError('');
    try {
      await api('/api/profile', { method: 'DELETE', body: { password: deletePassword } });
      logout();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <section className="card" aria-labelledby="sec-h">
      <h2 id="sec-h">Account security</h2>
      <form onSubmit={changePassword}>
        <label htmlFor="cp">Current password</label>
        <input id="cp" type="password" autoComplete="current-password" required value={current} onChange={(e) => setCurrent(e.target.value)} />
        <label htmlFor="np">New password (10+ characters)</label>
        <input id="np" type="password" autoComplete="new-password" required minLength={10} value={next} onChange={(e) => setNext(e.target.value)} />
        <p><button className="btn">Change password</button></p>
      </form>
      <p aria-live="polite">{error && <span className="err" role="alert">{error}</span>}{message && <span className="ok">{message}</span>}</p>
      <p><button className="btn o" onClick={signOutEverywhere}>Sign out on all devices</button></p>
      <h3>Delete my account</h3>
      <p className="note">This removes your profile, skills, CV, progress and applications. It cannot be undone.</p>
      {!confirmDelete ? (
        <button className="btn o" onClick={() => setConfirmDelete(true)}>I want to delete my account</button>
      ) : (
        <form onSubmit={deleteAccount}>
          <label htmlFor="dp">Enter your password to confirm</label>
          <input id="dp" type="password" autoComplete="current-password" required value={deletePassword} onChange={(e) => setDeletePassword(e.target.value)} />
          <p><button className="btn" style={{ background: 'var(--bad)', borderColor: 'var(--bad)' }}>Delete permanently</button></p>
        </form>
      )}
    </section>
  );
}
