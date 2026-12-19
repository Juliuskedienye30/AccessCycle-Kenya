import React from 'react';
import { Navigate, Route, Routes } from 'react-router-dom';
import Frame from './Frame.jsx';
import Dashboard from '../pages/admin/Dashboard.jsx';
import Users from '../pages/admin/Users.jsx';
import Employers from '../pages/admin/Employers.jsx';
import Jobs from '../pages/admin/Jobs.jsx';
import Learning from '../pages/admin/Learning.jsx';
import Reports from '../pages/admin/Reports.jsx';
import Profile from '../pages/admin/Profile.jsx';

const LINKS = [
  { to: '/admin', label: 'Overview', end: true },
  { to: '/admin/users', label: 'Users' },
  { to: '/admin/employers', label: 'Employers' },
  { to: '/admin/jobs', label: 'Jobs' },
  { to: '/admin/learning', label: 'Learning' },
  { to: '/admin/reports', label: 'Reports' },
  { to: '/admin/profile', label: 'Profile' },
];

export default function AdminShell() {
  return (
    <Frame links={LINKS} signOutOnMobile>
      <Routes>
        <Route index element={<Dashboard />} />
        <Route path="users" element={<Users />} />
        <Route path="employers" element={<Employers />} />
        <Route path="jobs" element={<Jobs />} />
        <Route path="learning" element={<Learning />} />
        <Route path="reports" element={<Reports />} />
        <Route path="profile" element={<Profile />} />
        <Route path="*" element={<Navigate to="/admin" replace />} />
      </Routes>
    </Frame>
  );
}
