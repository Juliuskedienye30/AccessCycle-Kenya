import React, { useState } from 'react';
import { Link } from 'react-router-dom';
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
      <NameForm />
      <PreferencesForm />
      <section className="card" aria-labelledby="skills-h">
        <h2 id="skills-h">Your skills</h2>
        <p className="note">Select only skills you really have. INUA compares only these with jobs.</p>
        <div className="row">
          {SK.map((s) => <button key={s} className="chip" aria-pressed={me.skills.includes(s)} onClick={() => toggleSkill(s)}>{s}</button>)}
        </div>
        <p role="status">{message}</p>
      </section>
      <div className="row">
        <Link className="btn o" to="/app/cv">My CV</Link>
        <Link className="btn o" to="/app/interview">Interview practice</Link>
      </div>
      <AccountSecurity />
    </>
  );
}

function NameForm() {
  const { me, reload } = useMe();
  const [name, setName] = useState(me.name || '');
  const [message, setMessage] = useState('');
  async function save(event) {
    event.preventDefault();
    try {
      await api('/api/profile', { method: 'PUT', body: { name } });
      await reload();
      setMessage('Saved.');
    } catch (e) { setMessage(e.message); }
  }
  return (
    <form className="card" onSubmit={save}>
      <label htmlFor="pname">Your name (shown on certificates and to employers you apply to)</label>
      <input id="pname" value={name} onChange={(e) => setName(e.target.value)} autoComplete="name" />
      <p><button className="btn o">Save name</button> <span role="status">{message}</span></p>
    </form>
  );
}
