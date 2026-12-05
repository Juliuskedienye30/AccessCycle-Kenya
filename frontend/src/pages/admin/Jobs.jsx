import React, { useState } from 'react';
import { api } from '../../api/client.js';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';

export default function Jobs() {
  const [jobs, retry] = useLoad('/api/admin/jobs');
  const [evidence, setEvidence] = useState({});
  const [error, setError] = useState('');
  const act = async (j, action) => { await api(`/api/admin/jobs/${j.id}/${action}`, { method: 'POST' }); retry(); };
  const verify = async (j, verified) => {
    setError('');
    try {
      await api(`/api/admin/jobs/${j.id}/accessibility`, { method: 'POST', body: { verified, evidence: evidence[j.id] || '' } });
      retry();
    } catch (e) {
      setError(e.message);
    }
  };
  return (
    <>
      <h1>Jobs</h1>
      {error && <p className="err" role="alert">{error}</p>}
      <State s={jobs} retry={retry}>
        {(d) => d.jobs.map((j) => (
          <div className="card" key={j.id}>
            <b>{j.title}</b> · {j.employer} · {j.closed ? 'closed' : j.approved ? 'published' : <b className="err">not published</b>}{j.reports > 0 && <> · <b className="err">{j.reports} open reports</b></>}
            <p>{j.source_type === 'partner' ? `Partner feed: ${j.source_name}` : 'Employer-posted'}{j.source_url && <> · <a href={j.source_url} target="_blank" rel="noopener noreferrer">Source posting</a></>}</p>
            <p><b>Accessibility:</b> {j.accessibility_details || 'Not stated'} · {j.accessibility_verified ? 'Verified' : 'Unverified'}</p>
            {j.accessibility_details && <div>
              <label htmlFor={`evidence-${j.id}`}>Admin verification note</label>
              <textarea id={`evidence-${j.id}`} rows={2} value={evidence[j.id] || ''} onChange={(e) => setEvidence({ ...evidence, [j.id]: e.target.value })} />
              {j.accessibility_verified
                ? <button className="btn o" onClick={() => verify(j, false)}>Remove verification</button>
                : <button className="btn o" onClick={() => verify(j, true)}>Verify accessibility information</button>}
            </div>}
            <p>{j.approved ? <button className="btn o" onClick={() => act(j, 'unpublish')}>Unpublish</button> : <button className="btn" onClick={() => act(j, 'approve')}>Approve</button>}</p>
          </div>
        ))}
      </State>
    </>
  );
}
