import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { useMe } from '../../context/AuthContext.jsx';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';
import { fmtDate } from '../../api/client.js';

const MODES = ['all', 'remote', 'hybrid', 'on-site', 'gig', 'internship'];

export default function Work() {
  const { me } = useMe();
  const [mode, setMode] = useState('all');
  const [accessibility, setAccessibility] = useState('all');
  const [showAll, setShowAll] = useState(false);
  const params = new URLSearchParams();
  if (mode !== 'all') params.set('mode', mode);
  if (accessibility !== 'all') params.set('accessibility', accessibility);
  const query = params.toString();
  const [jobs, retry] = useLoad('/api/jobs' + (query ? `?${query}` : ''), [me.skills.length]);
  const [applications] = useLoad('/api/applications');
  const limit = me.prefs?.reduce_scrolling && !showAll ? 3 : Infinity;

  return (
    <>
      <h1>Find work</h1>
      {me.skills.length === 0 && (
        <div className="card"><p>Add your skills so INUA can rank jobs for you.</p><Link className="btn" to="/app/profile">Add skills</Link></div>
      )}
      <div className="row" role="group" aria-label="Type of work">
        {MODES.map((m) => <button key={m} className="chip" aria-pressed={mode === m} onClick={() => setMode(m)}>{m === 'all' ? 'All' : m}</button>)}
      </div>
      <div className="row" role="group" aria-label="Accessibility information">
        <button className="chip" aria-pressed={accessibility === 'all'} onClick={() => setAccessibility('all')}>All accessibility information</button>
        <button className="chip" aria-pressed={accessibility === 'verified'} onClick={() => setAccessibility('verified')}>Verified inclusive</button>
        <button className="chip" aria-pressed={accessibility === 'reported'} onClick={() => setAccessibility('reported')}>Employer-reported</button>
      </div>
      <p className="note">Jobs with verified accessibility information are shown first. Jobs without details remain available unless you choose a filter.</p>
      <State s={jobs} retry={retry}>
        {(d) => (
          <>
            {d.jobs.length === 0 && <p>No jobs of this type right now.</p>}
            {d.jobs.slice(0, limit).map((j) => (
              <div className="card" key={j.id}>
                <h2><Link to={`/app/work/${j.id}`}>{j.title}</Link></h2>
                <p>{j.employer} · {j.location} · apply by {fmtDate(j.deadline)}</p>
                <p>
                  {j.source_type === 'partner' && <span className="tag">Partner listing</span>}{' '}
                  <span className="tag">{j.accessibility.status === 'verified' ? 'Accessibility verified' : j.accessibility.status === 'reported' ? 'Accessibility reported' : 'Accessibility not stated'}</span>
                </p>
                <p><span className="tag">{j.mode}</span> <span className="tag">{j.experience_level}</span> <span className="tag">{j.category}</span></p>
                <p><b>{j.match.score}/{j.match.total}</b> skills match{j.match.gap.length > 0 && <> — gap: <span className="err">{j.match.gap.join(', ')}</span></>}</p>
              </div>
            ))}
            {d.jobs.length > limit && <button className="btn o" onClick={() => setShowAll(true)}>Show all {d.jobs.length} jobs</button>}
          </>
        )}
      </State>
      <p className="note">Tip: open Ask INUA and upload a job poster to have it explained and compared with your skills. Partner listings link to the original employer posting.</p>
      <h2>My applications</h2>
      <State s={applications} retry={() => {}}>
        {(d) => d.applications.length === 0 ? <p>You have not applied yet.</p> : d.applications.map((a) => (
          <div className="card" key={a.id}>{a.title} · {a.employer} · <b>{a.status}</b>{a.note && <p className="note">Employer note: {a.note}</p>}</div>
        ))}
      </State>
    </>
  );
}
