import React from 'react';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';

export default function Dashboard() {
  const [stats, retryStats] = useLoad('/api/admin/stats');
  const [ai, retryAi] = useLoad('/api/admin/ai');
  return (
    <>
      <h1>Overview</h1>
      <State s={stats} retry={retryStats}>
        {(d) => (
          <div className="card">
            <p>Users: {Object.entries(d.users).map(([k, v]) => `${k} ${v}`).join(' · ') || 'none'}</p>
            <p>Jobs: {d.jobs} ({d.published} published) · Applications: {d.applications}</p>
            <p>Lessons completed: {d.lessons_completed} · Open reports: <b>{d.open_reports}</b></p>
          </div>
        )}
      </State>
      <h2>AI use</h2>
      <p className="note">Counts only. INUA does not store what users type to the assistant.</p>
      <State s={ai} retry={retryAi}>
        {(d) => (
          <div className="card">
            <p>AI calls in the last 24 hours: <b>{d.ai_calls_24h}</b></p>
            {Object.entries(d.by_intent).map(([k, v]) => <p key={k}>{k}: {v}</p>)}
          </div>
        )}
      </State>
    </>
  );
}
