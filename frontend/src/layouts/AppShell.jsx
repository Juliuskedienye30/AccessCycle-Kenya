import React from 'react';
import { Navigate, Route, Routes, useLocation } from 'react-router-dom';
import { useMe } from '../context/AuthContext.jsx';
import Frame from './Frame.jsx';
import Companion from '../components/Companion.jsx';
import Home from '../pages/individual/Home.jsx';
import Welcome from '../pages/individual/Welcome.jsx';
import Learn from '../pages/individual/Learn.jsx';
import Lesson from '../pages/individual/Lesson.jsx';
import Course from '../pages/individual/Course.jsx';
import Topic from '../pages/individual/Topic.jsx';
import ModuleExam from '../pages/individual/ModuleExam.jsx';
import Certificate from '../pages/individual/Certificate.jsx';
import VoiceCommandButton from '../components/VoiceCommandButton.jsx';
import Work from '../pages/individual/Work.jsx';
import JobPage from '../pages/individual/JobPage.jsx';
import CV from '../pages/individual/CV.jsx';
import Interview from '../pages/individual/Interview.jsx';
import Grow from '../pages/individual/Grow.jsx';
import Profile from '../pages/individual/Profile.jsx';

const LINKS = [
  { to: '/app', label: 'Home', end: true },
  { to: '/app/learn', label: 'Learn' },
  { to: '/app/work', label: 'Work' },
  { to: '/app/grow', label: 'Grow' },
  { to: '/app/profile', label: 'Profile' },
];

/** Individual workspace. New users are first asked how they want INUA to work for them. */
export default function AppShell() {
  const { me } = useMe();
  const { pathname } = useLocation();
  if (!me.prefs?.onboarded && !pathname.endsWith('/welcome')) return <Navigate to="/app/welcome" replace />;
  return (
    <Frame links={LINKS} extra={<Companion />} wide={pathname === '/app/profile'}>
      <VoiceCommandButton />
      <Routes>
        <Route index element={<Home />} />
        <Route path="welcome" element={<Welcome />} />
        <Route path="learn" element={<Learn />} />
        <Route path="learn/course/:cid" element={<Course />} />
        <Route path="learn/topic/:tid" element={<Topic />} />
        <Route path="learn/exam/:mid" element={<ModuleExam />} />
        <Route path="learn/certificate/:mid" element={<Certificate />} />
        <Route path="learn/:cid/:lid" element={<Lesson />} />
        <Route path="work" element={<Work />} />
        <Route path="work/:jid" element={<JobPage />} />
        <Route path="cv" element={<CV />} />
        <Route path="interview" element={<Interview />} />
        <Route path="grow" element={<Grow />} />
        <Route path="profile" element={<Profile />} />
        <Route path="*" element={<Navigate to="/app" replace />} />
      </Routes>
    </Frame>
  );
}
