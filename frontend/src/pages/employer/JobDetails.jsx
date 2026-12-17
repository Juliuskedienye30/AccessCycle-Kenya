import React, { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { api } from '../../api/client.js';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';
import JobForm from '../../components/employer/JobForm.jsx';
import CandidateCard from '../../components/employer/CandidateCard.jsx';

export default function JobDetails() {
  const { jid } = useParams();
  const [data, retry] = useLoad('/api/employer/jobs/' + jid);
  const [editing, setEditing] = useState(false);

  async function close() {
    await api(`/api/employer/jobs/${jid}/close`, { method: 'POST' });
    retry();
  }

  return (
    <State s={data} retry={retry}>
      {({ job, applicants }) => (
        <>
          <Link className="backlink" to="/employer">← Jobs</Link>
          <h1>{job.title}</h1>
          <p><span className="tag">{job.closed ? 'closed' : job.approved ? 'live' : 'waiting for approval'}</span> <span className="tag">{job.mode}</span></p>
          <div className="row">
            <button className="btn o" onClick={() => setEditing(!editing)}>{editing ? 'Cancel editing' : 'Edit job'}</button>
            {!job.closed && <button className="btn o" onClick={close}>Close job</button>}
          </div>
          {editing && <JobForm initial={job} submitLabel="Save changes" onSubmit={async (values) => {
            const r = await api('/api/employer/jobs/' + jid, { method: 'PUT', body: values });
            retry();
            return `Saved: ${r.status}.`;
          }} />}
          <h2>Applicants ({applicants.length})</h2>
          <p className="note">You see skills and skill match only. INUA never ranks, filters or rejects anyone because of disability.</p>
          {applicants.map((a) => <CandidateCard key={a.application_id} applicant={a} onChanged={retry} />)}
        </>
      )}
    </State>
  );
}
