import React, { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { api, fmtDate } from '../../api/client.js';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';
import Explain from '../../components/Explain.jsx';

export default function JobPage() {
  const { jid } = useParams();
  const [job, retry] = useLoad('/api/jobs/' + jid);
  const [cv] = useLoad('/api/career/cv');
  const [reviewed, setReviewed] = useState(false);
  const [status, setStatus] = useState('');
  const [reason, setReason] = useState('');
  const [reportMsg, setReportMsg] = useState('');

  async function apply() {
    try {
      await api(`/api/jobs/${jid}/apply`, { method: 'POST', body: { confirm: true } });
      setStatus('Application submitted. You can follow it under Work, My applications.');
    } catch (e) {
      setStatus(e.message);
    }
  }

  async function report(event) {
    event.preventDefault();
    try {
      await api(`/api/jobs/${jid}/report`, { method: 'POST', body: { reason } });
      setReportMsg('Thank you. A moderator will review this job.');
      setReason('');
    } catch (e) {
      setReportMsg(e.message);
    }
  }

  return (
    <State s={job} retry={retry}>
      {(j) => (
        <>
          <Link className="backlink" to="/app/work">← Jobs</Link>
          <h1>{j.title}</h1>
          <p>{j.employer} · {j.location} · {j.mode} · {j.experience_level} level · apply by {fmtDate(j.deadline)}</p>
          <div className="card">
            <h2>About the job</h2>
            <p>{j.description}</p>
            <h3>What they ask for</h3>
            <p>{j.requirements}</p>
          </div>
          <div className="card">
            <h2>Your match: {j.match.score}/{j.match.total}</h2>
            <p className="ok">Matched: {j.match.matched.join(', ') || 'none yet'}</p>
            {j.match.gap.length > 0 && <p className="err">Potential gap: {j.match.gap.join(', ')}</p>}
            <h3>Recommended next step</h3>
            {j.next_step.type === 'learn'
              ? <Link className="btn" to="/app/learn">Learn: {j.next_step.course}</Link>
              : <><Link className="btn" to="/app/cv">Prepare your CV</Link> <Link className="btn o" to="/app/interview">Practise this interview</Link></>}
          </div>
          <Explain jid={jid} />
          {j.sample ? (
            <section className="card" aria-labelledby="apply-h">
              <h2 id="apply-h">This is a sample listing</h2>
              <p>It shows how a real job looks, but it is not a real vacancy, so it cannot be applied to. Real jobs appear here when employers post them.</p>
            </section>
          ) : (<section className="card" aria-labelledby="apply-h">
            <h2 id="apply-h">Review and apply</h2>
            {cv.data?.missing.length > 0 && <p className="err">Your CV is missing: {cv.data.missing.join(', ')}. <Link to="/app/cv">Finish it first</Link>.</p>}
            <p className="note">INUA never applies for you. Nothing is sent until you tick the box and press Apply.</p>
            <label style={{ fontWeight: 400 }}><input type="checkbox" style={{ width: 'auto' }} checked={reviewed} onChange={(e) => setReviewed(e.target.checked)} /> I reviewed my CV and I want to apply for this job</label>
            <p><button className="btn" disabled={!reviewed} onClick={apply}>Apply now</button></p>
            <p role="status">{status}</p>
          </section>)}
          <details className="card">
            <summary>Report this job</summary>
            <form onSubmit={report}>
              <label htmlFor="rr">What is wrong with it?</label>
              <textarea id="rr" rows={2} value={reason} onChange={(e) => setReason(e.target.value)} />
              <p><button className="btn o">Send report</button></p>
              <p role="status">{reportMsg}</p>
            </form>
          </details>
        </>
      )}
    </State>
  );
}
