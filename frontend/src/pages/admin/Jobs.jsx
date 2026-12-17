import React from 'react';
import { api } from '../../api/client.js';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';

function SampleCleanup({ jobs, onDone }) {
  const count = jobs.data ? jobs.data.jobs.filter((j) => j.sample).length : 0;
  if (!count) return null;
  async function remove() {
    if (!window.confirm(`Remove all ${count} sample jobs? Real jobs are not touched.`)) return;
    await api('/api/admin/jobs/sample', { method: 'DELETE' });
    onDone();
  }
  return (
    <div className="card">
      <p>{count} sample jobs are listed. They are labelled for users and cannot be applied to. Remove them before a real launch.</p>
      <button className="btn o" onClick={remove}>Remove sample jobs</button>
    </div>
  );
}

export default function Jobs() {
  const [jobs, retry] = useLoad('/api/admin/jobs');
  const act = async (j, action) => { await api(`/api/admin/jobs/${j.id}/${action}`, { method: 'POST' }); retry(); };
  return (
    <>
      <h1>Jobs</h1>
      <SampleCleanup jobs={jobs} onDone={retry} />
      <State s={jobs} retry={retry}>
        {(d) => d.jobs.map((j) => (
          <div className="card" key={j.id}>
            <b>{j.title}</b>{j.sample && <> <span className="tag">sample</span></>} · {j.employer} · {j.closed ? 'closed' : j.approved ? 'published' : <b className="err">not published</b>}{j.reports > 0 && <> · <b className="err">{j.reports} open reports</b></>}
            <p>{j.approved ? <button className="btn o" onClick={() => act(j, 'unpublish')}>Unpublish</button> : <button className="btn" onClick={() => act(j, 'approve')}>Approve</button>}</p>
          </div>
        ))}
      </State>
    </>
  );
}
