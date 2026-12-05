import React from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../../api/client.js';
import { useMe } from '../../context/AuthContext.jsx';
import PreferencesForm from '../../components/PreferencesForm.jsx';

export default function Welcome() {
  const { reload } = useMe();
  const navigate = useNavigate();

  async function finish() {
    await api('/api/accessibility', { method: 'PUT', body: { onboarded: true } });
    await reload();
    navigate('/app');
  }

  return (
    <>
      <h1>Welcome to INUA</h1>
      <p>Choose how you want INUA to talk with you. You can skip this and change it later in Profile.</p>
      <PreferencesForm />
      <div className="row">
        <button className="btn" onClick={finish}>Continue</button>
        <button className="btn o" onClick={finish}>Skip for now</button>
      </div>
    </>
  );
}
