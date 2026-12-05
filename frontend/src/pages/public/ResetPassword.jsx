import React, { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { api } from '../../api/client.js';

export default function ResetPassword() {
  const [params] = useSearchParams();
  const [password, setPassword] = useState('');
  const [done, setDone] = useState(false);
  const [error, setError] = useState('');

  async function submit(event) {
    event.preventDefault();
    setError('');
    try {
      await api('/api/auth/reset', { method: 'POST', body: { token: params.get('token') || '', new_password: password } });
      setDone(true);
    } catch (e) {
      setError(e.message);
    }
  }

  if (done) {
    return <main id="main" tabIndex={-1}><h1>Password changed</h1><p className="ok" role="status">You can now sign in with your new password.</p><Link className="btn" to="/login">Sign in</Link></main>;
  }
  return (
    <main id="main" tabIndex={-1}>
      <h1>Choose a new password</h1>
      <form className="card" onSubmit={submit}>
        <label htmlFor="rp">New password (10+ characters)</label>
        <input id="rp" type="password" required minLength={10} autoComplete="new-password" value={password} onChange={(e) => setPassword(e.target.value)} />
        {error && <p className="err" role="alert">{error}</p>}
        <p><button className="btn">Save new password</button></p>
      </form>
    </main>
  );
}
