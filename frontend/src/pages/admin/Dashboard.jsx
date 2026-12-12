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
        {(data) => {
          const users = Object.entries(data.users || {}).sort(([a], [b]) => a.localeCompare(b));
          const userTotal = users.reduce((sum, [, count]) => sum + count, 0);
          const rolesMax = Math.max(1, ...users.map(([, count]) => count));
          return (
            <>
              <section className="admin-grid" aria-label="Platform totals">
                <article className="admin-stat"><strong>{userTotal}</strong><span>Users</span></article>
                <article className="admin-stat"><strong>{data.published}</strong><span>Published jobs</span></article>
                <article className="admin-stat"><strong>{data.applications}</strong><span>Applications</span></article>
                <article className="admin-stat"><strong>{data.lessons_completed}</strong><span>Lessons completed</span></article>
              </section>
              <div className="admin-charts">
                <figure className="card admin-chart">
                  <figcaption><h2>Community by account type</h2></figcaption>
                  {users.length ? (
                    <ul className="chart-rows">
                      {users.map(([role, count]) => (
                        <li key={role}>
                          <span>{role}</span>
                          <progress max={rolesMax} value={count} aria-label={`${count} ${role} accounts`} />
                          <strong>{count}</strong>
                        </li>
                      ))}
                    </ul>
                  ) : <p className="chart-empty">No user accounts yet.</p>}
                </figure>
                <section className="card admin-chart" aria-labelledby="review-heading">
                  <h2 id="review-heading">Needs attention</h2>
                  <p><strong>{data.open_reports}</strong> open reports</p>
                  <p><strong>{data.jobs - data.published}</strong> jobs not currently published</p>
                  <p><strong>{data.jobs}</strong> total jobs</p>
                </section>
              </div>
            </>
          );
        }}
      </State>
      <h2>AI use</h2>
      <p className="note">Counts only. INUA does not store what users type to the assistant.</p>
      <State s={ai} retry={retryAi}>
        {(data) => {
          const intents = Object.entries(data.by_intent || {}).sort(([, a], [, b]) => b - a);
          const max = Math.max(1, ...intents.map(([, count]) => count));
          return (
            <div className="admin-charts">
              <section className="card admin-chart" aria-labelledby="ai-calls-heading">
                <h2 id="ai-calls-heading">Recent calls</h2>
                <p className="admin-stat"><strong>{data.ai_calls_24h}</strong><span>AI calls in the last 24 hours</span></p>
              </section>
              <figure className="card admin-chart">
                <figcaption><h2>Assistant interactions by intent</h2></figcaption>
                <p className="note">All time</p>
                {intents.length ? (
                  <ul className="chart-rows">
                    {intents.map(([intent, count]) => (
                      <li key={intent}>
                        <span>{intent.replaceAll('_', ' ')}</span>
                        <progress max={max} value={count} aria-label={`${count} ${intent} interactions`} />
                        <strong>{count}</strong>
                      </li>
                    ))}
                  </ul>
                ) : <p className="chart-empty">No assistant interactions recorded yet.</p>}
              </figure>
            </div>
          );
        }}
      </State>
    </>
  );
}
