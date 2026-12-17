import React from 'react';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';
import CandidateCard from '../../components/employer/CandidateCard.jsx';

export default function Candidates() {
  const [apps, retry] = useLoad('/api/employer/applications');
  return (
    <>
      <h1>Candidates</h1>
      <p className="note">Skills and skill match only. A person makes every shortlist and decline decision.</p>
      <State s={apps} retry={retry}>
        {(d) => d.applications.length === 0 ? <p>No applications yet.</p> : d.applications.map((a) => <CandidateCard key={a.application_id} applicant={a} onChanged={retry} headingLevel={2} />)}
      </State>
    </>
  );
}
