import React from 'react';
import { Link } from 'react-router-dom';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';

export default function Dashboard() {
  const [jobs, retry] = useLoad('/api/employer/jobs');
  return (
    <>
      <h1>Your jobs</h1>
      <p><Link className="btn" to="/employer/jobs/new">Post a job</Link></p>
      <State s={jobs} retry={retry}>
        {(d) => d.jobs.length === 0 ? <p>You have not posted a job yet.</p> : d.jobs.map((j) => (
          <div className="card" key={j.id}>
            <h2><Link to={`/employer/jobs/${j.id}`}>{j.title}</Link></h2>
            <p><span className="tag">{j.closed ? 'closed' : j.approved ? 'live' : 'waiting for approval'}</span> <span className="tag">{j.mode}</span> · {j.applications} applications</p>
          </div>
        ))}
      </State>
    </>
  );
}
