import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../../api/client.js';

export default function ForgotPassword() {
  const [email, setEmail] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  async function submit(event) {
    event.preventDefault();
    setError('');
    setBusy(true);
    try {
      const result = await api('/api/auth/forgot', { method: 'POST', body: { email } });
      setMessage(result.message);
    } catch (e) {
      setError(e.message);
    }
    setBusy(false);
  }

  return (
    <main id="main" tabIndex={-1}>
      <h1>Forgot your password?</h1>
      <form className="card" onSubmit={submit}>
        <label htmlFor="fe">Email</label>
        <input id="fe" type="email" required autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        <p><button className="btn" disabled={busy}>{busy ? 'Please wait…' : 'Send reset link'}</button></p>
        <div aria-live="polite">{message && <p className="ok">{message}</p>}{error && <p className="err" role="alert">{error}</p>}</div>
        <p><Link to="/login">Back to sign in</Link></p>
      </form>
    </main>
  );
}
