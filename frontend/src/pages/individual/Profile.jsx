import React, { useState } from 'react';
import { api } from '../../api/client.js';
import { SK } from '../../constants.js';
import { useMe } from '../../context/AuthContext.jsx';
import PreferencesForm from '../../components/PreferencesForm.jsx';
import AccountSecurity from '../../components/AccountSecurity.jsx';

export default function Profile() {
  const { me, reload } = useMe();
  const [message, setMessage] = useState('');

  async function toggleSkill(skill) {
    const skills = me.skills.includes(skill) ? me.skills.filter((s) => s !== skill) : [...me.skills, skill];
    try {
      await api('/api/profile', { method: 'PUT', body: { skills } });
      await reload();
      setMessage('Saved.');
    } catch (e) {
      setMessage(e.message);
    }
  }

  return (
    <>
      <h1>Profile</h1>
      <AccountDetails />
      <PreferencesForm />
      <section className="card" aria-labelledby="skills-h">
        <h2 id="skills-h">Your skills</h2>
        <p className="note">Select only skills you really have. INUA compares only these with jobs.</p>
        <div className="row">
          {SK.map((s) => <button key={s} className="chip" aria-pressed={me.skills.includes(s)} onClick={() => toggleSkill(s)}>{s}</button>)}
        </div>
        <p role="status">{message}</p>
      </section>
      <AccountSecurity />
    </>
  );
}

function AccountDetails() {
  const { me, reload } = useMe();
  const [name, setName] = useState(me.name || '');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  async function save(event) {
    event.preventDefault();
    setMessage('');
    setError('');
    try {
      await api('/api/profile', { method: 'PUT', body: { name } });
      await reload();
      setMessage('Saved.');
    } catch (e) { setError(e.message); }
  }

  return (
    <section className="card" aria-labelledby="account-details-heading">
      <h2 id="account-details-heading">Account details</h2>
      <p><b>Account email:</b> {me.email}</p>
      <form onSubmit={save}>
        <label htmlFor="pname">Your name (shown on certificates)</label>
        <input id="pname" value={name} onChange={(e) => setName(e.target.value)} autoComplete="name" maxLength={120} />
        <p><button className="btn">Save name</button> <span role="status">{message}</span></p>
        {error && <p className="err" role="alert">{error}</p>}
      </form>
    </section>
  );
}
