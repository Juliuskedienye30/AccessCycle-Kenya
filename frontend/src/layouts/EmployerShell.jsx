import React from 'react';
import { Navigate, Route, Routes } from 'react-router-dom';
import Frame from './Frame.jsx';
import Dashboard from '../pages/employer/Dashboard.jsx';
import CreateJob from '../pages/employer/CreateJob.jsx';
import JobDetails from '../pages/employer/JobDetails.jsx';
import Candidates from '../pages/employer/Candidates.jsx';
import Company from '../pages/employer/Company.jsx';

const LINKS = [
  { to: '/employer', label: 'Jobs', end: true },
  { to: '/employer/candidates', label: 'Candidates' },
  { to: '/employer/company', label: 'Company' },
];

export default function EmployerShell() {
  return (
    <Frame links={LINKS} signOutOnMobile>
      <Routes>
        <Route index element={<Dashboard />} />
        <Route path="jobs/new" element={<CreateJob />} />
        <Route path="jobs/:jid" element={<JobDetails />} />
        <Route path="candidates" element={<Candidates />} />
        <Route path="company" element={<Company />} />
        <Route path="*" element={<Navigate to="/employer" replace />} />
      </Routes>
    </Frame>
  );
}
