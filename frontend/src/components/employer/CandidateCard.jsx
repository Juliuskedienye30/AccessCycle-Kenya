import React, { useState } from 'react';
import { api } from '../../api/client.js';

/** One applicant: skills and match only. A person chooses the status; declining always needs a reason. */
export default function CandidateCard({ applicant, onChanged, headingLevel = 3 }) {
  const Heading = `h${headingLevel}`;
  const [status, setStatus] = useState(applicant.status);
  const [note, setNote] = useState(applicant.note || '');
  const [message, setMessage] = useState('');

  async function save() {
    if (status === 'declined' && note.trim().length < 5) {
      setMessage('Please give a short reason when declining a candidate.');
      return;
    }
    try {
      await api(`/api/employer/applications/${applicant.application_id}/status`, { method: 'POST', body: { status, note } });
      setMessage('Saved.');
      onChanged && onChanged();
    } catch (e) {
      setMessage(e.message);
    }
  }

  return (
    <article className="card">
      <Heading>{applicant.candidate} <span className="note">for {applicant.job}</span></Heading>
      <p>Skill match: <b>{applicant.match}</b>{applicant.gap.length > 0 && <> · gap: {applicant.gap.join(', ')}</>}</p>
      <p>Skills: {applicant.skills.join(', ') || 'none listed'}</p>
      {applicant.contact && <p>Contact: <a href={`mailto:${applicant.contact}`}>{applicant.contact}</a></p>}
      <label htmlFor={`st${applicant.application_id}`}>Status</label>
      <select id={`st${applicant.application_id}`} value={status} onChange={(e) => setStatus(e.target.value)}>
        {['submitted', 'shortlisted', 'declined', 'hired'].map((s) => <option key={s}>{s}</option>)}
      </select>
      {status === 'declined' && (
        <>
          <label htmlFor={`nt${applicant.application_id}`}>Reason (shown to the candidate)</label>
          <input id={`nt${applicant.application_id}`} value={note} onChange={(e) => setNote(e.target.value)} />
        </>
      )}
      <p><button className="btn o" onClick={save}>Save status</button></p>
      <p role="status">{message}</p>
    </article>
  );
}
