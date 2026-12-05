import React, { useEffect, useState } from 'react';
import { api } from '../../api/client.js';

const FIELDS = [['name', 'Company name'], ['description', 'What does your company do?'], ['website', 'Website'], ['location', 'Location']];

export default function Company() {
  const [form, setForm] = useState({ name: '', description: '', website: '', location: '' });
  const [verified, setVerified] = useState(false);
  const [message, setMessage] = useState('');

  useEffect(() => {
    api('/api/employer/company').then((d) => { setForm((f) => ({ ...f, ...d.company })); setVerified(d.verified); }).catch((e) => setMessage(e.message));
  }, []);

  async function save(event) {
    event.preventDefault();
    try {
      await api('/api/employer/company', { method: 'PUT', body: form });
      setMessage('Saved.');
    } catch (e) {
      setMessage(e.message);
    }
  }

  return (
    <>
      <h1>Company profile</h1>
      <p>{verified ? <span className="ok">Verified: your jobs are published straight away.</span> : 'Not verified yet: an administrator reviews each job before it is published.'}</p>
      <form className="card" onSubmit={save}>
        {FIELDS.map(([k, label]) => (
          <div key={k}><label htmlFor={'c' + k}>{label}</label><input id={'c' + k} value={form[k] || ''} onChange={(e) => setForm({ ...form, [k]: e.target.value })} /></div>
        ))}
        <p><button className="btn">Save</button></p>
        <p role="status">{message}</p>
      </form>
    </>
  );
}
