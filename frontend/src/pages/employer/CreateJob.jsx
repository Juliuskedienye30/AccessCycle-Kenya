import React from 'react';
import { Link } from 'react-router-dom';
import { api } from '../../api/client.js';
import JobForm from '../../components/employer/JobForm.jsx';

export default function CreateJob() {
  return (
    <>
      <Link className="backlink" to="/employer">← Jobs</Link>
      <h1>Post a job</h1>
      <p className="note">Describe the work and the skills needed. Please do not list requirements that are not essential to the job: they can exclude capable people.</p>
      <JobForm submitLabel="Submit job" onSubmit={async (values) => {
        const r = await api('/api/employer/jobs', { method: 'POST', body: values });
        return `Submitted: ${r.status}.`;
      }} />
    </>
  );
}
