import React, { useState } from 'react';
import { api } from '../../api/client.js';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';
import CVSummary from '../../components/CVSummary.jsx';

const CORE = { role: 'What type of work are you looking for?', experience: 'Tell me about your experience, paid or unpaid.', education: 'What have you studied?', name: 'What name should the CV show?' };
const OPTIONAL = { projects: 'Projects you have completed (optional)', certifications: 'Certificates or training (optional)' };
const NONE = 'I don’t have this information yet.';

function cvText(cv) {
  const s = cv.sections;
  const lines = [s.name, s.role && `Target role: ${s.role}`, s.skills.length && `Skills: ${s.skills.join(', ')}`, s.experience && `Experience:\n${s.experience}`,
    s.education && `Education:\n${s.education}`, s.projects && `Projects:\n${s.projects}`, s.certifications && `Certifications:\n${s.certifications}`];
  return lines.filter(Boolean).join('\n\n');   // only what the user provided: nothing is invented
}

export default function CV() {
  const [loaded, retry] = useLoad('/api/career/cv');
  const [updated, setUpdated] = useState(null);
  const [value, setValue] = useState('');
  const [error, setError] = useState('');

  async function save(key) {
    setError('');
    try {
      setUpdated(await api('/api/career/cv', { method: 'PUT', body: { [key]: value } }));
      setValue('');
    } catch (e) {
      setError(e.message);
    }
  }

  function download(cv) {
    const url = URL.createObjectURL(new Blob([cvText(cv)], { type: 'text/plain' }));
    const link = Object.assign(document.createElement('a'), { href: url, download: 'my-cv.txt' });
    link.click();
    URL.revokeObjectURL(url);
  }

  return (
    <>
      <h1>Build your CV</h1>
      <State s={loaded} retry={retry}>
        {(first) => {
          const cv = updated || first;
          const key = cv.missing.find((k) => CORE[k]);
          const optionalKey = !key && Object.keys(OPTIONAL).find((k) => !cv.sections[k]);
          const asking = key || optionalKey;
          return (
            <>
              {asking && (
                <div className="card">
                  <label htmlFor="cvq"><b>{CORE[asking] || OPTIONAL[asking]}</b></label>
                  <textarea id="cvq" rows={3} value={value} onChange={(e) => setValue(e.target.value)} />
                  {error && <p className="err">{error}</p>}
                  <p><button className="btn" disabled={!value.trim()} onClick={() => save(asking)}>Save answer</button></p>
                </div>
              )}
              <div className="card" id="cvout">
                <h2>{cv.sections.name || 'Your name'}</h2>
                {['role', 'experience', 'education', 'projects', 'certifications'].map((k) => (
                  <p key={k}><b>{k}:</b> {cv.sections[k] || (k in OPTIONAL ? '—' : <i className="err">{NONE}</i>)}</p>
                ))}
                <p><b>skills:</b> {cv.sections.skills.join(', ') || <i className="err">{NONE}</i>}</p>
              </div>
              <p className="note">{cv.note} Review everything before sharing it.</p>
              <div className="row">
                <button className="btn o" onClick={() => download(cv)}>Download as text</button>
                <button className="btn o" onClick={() => window.print()}>Print or save as PDF</button>
              </div>
              <CVSummary />
            </>
          );
        }}
      </State>
    </>
  );
}
