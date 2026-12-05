import React, { useState } from 'react';
import { api } from '../../api/client.js';

const EMPTY = { title: '', skills: '', location: '', mode: 'remote', experience_level: 'entry', category: '', deadline: '', description: '', requirements: '', accessibility_details: '' };

/** Create or edit a job. "Improve with AI" only rewrites the wording; the employer reviews and publishes. */
export default function JobForm({ initial, onSubmit, submitLabel = 'Save job' }) {
  const [f, setF] = useState(initial ? { ...EMPTY, ...initial, skills: (initial.skills || []).join(', ') } : EMPTY);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const skillList = () => f.skills.split(',').map((s) => s.trim()).filter(Boolean);

  async function improve() {
    setError('');
    setMessage('');
    try {
      const r = await api('/api/employer/ai/improve', { method: 'POST', body: { description: f.description, skills: skillList() } });
      setF({ ...f, description: r.text });
      setMessage(r.note);
    } catch (e) {
      setError(e.message);
    }
  }

  async function submit(event) {
    event.preventDefault();
    setError('');
    setMessage('');
    try {
      setMessage(await onSubmit({ ...f, skills: skillList() }));
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <form className="card" onSubmit={submit}>
      <label htmlFor="jt">Job title</label>
      <input id="jt" required value={f.title} onChange={set('title')} />
      <label htmlFor="js">Required skills (comma separated)</label>
      <input id="js" required value={f.skills} onChange={set('skills')} placeholder="Customer service, Communication" />
      <label htmlFor="jl">Location</label>
      <input id="jl" value={f.location} onChange={set('location')} />
      <label htmlFor="jm">Work mode</label>
      <select id="jm" value={f.mode} onChange={set('mode')}>{['remote', 'hybrid', 'on-site', 'gig', 'internship'].map((m) => <option key={m}>{m}</option>)}</select>
      <label htmlFor="jx">Experience level</label>
      <select id="jx" value={f.experience_level} onChange={set('experience_level')}>{['entry', 'intermediate', 'senior'].map((m) => <option key={m}>{m}</option>)}</select>
      <label htmlFor="jc">Category</label>
      <input id="jc" value={f.category} onChange={set('category')} />
      <label htmlFor="jd">Description</label>
      <textarea id="jd" rows={5} value={f.description} onChange={set('description')} />
      <p><button type="button" className="btn o" onClick={improve} disabled={f.description.trim().length < 10}>✦ Improve wording with AI</button></p>
      <label htmlFor="jr">Requirements</label>
      <textarea id="jr" rows={3} value={f.requirements} onChange={set('requirements')} />
      <label htmlFor="ja">Workplace accessibility information (optional)</label>
      <textarea id="ja" rows={3} value={f.accessibility_details} onChange={set('accessibility_details')} placeholder="For example: step-free entrance, accessible restroom, or flexible interview format" />
      <p className="note">Describe verified features only. Applicants see this as employer-reported until an admin reviews it.</p>
      <label htmlFor="jdl">Application deadline</label>
      <input id="jdl" type="date" value={f.deadline} onChange={set('deadline')} />
      <p><button className="btn">{submitLabel}</button></p>
      <div aria-live="polite">{error && <p className="err" role="alert">{error}</p>}{message && <p className="ok">{message}</p>}</div>
    </form>
  );
}
