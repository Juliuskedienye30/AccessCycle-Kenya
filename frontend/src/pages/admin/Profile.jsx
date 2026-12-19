import React, { useEffect, useState } from 'react';
import { Check, Mail, ShieldCheck, UserRound } from 'lucide-react';
import { api } from '../../api/client.js';
import ProfilePhotoUpload from '../../components/ProfilePhotoUpload.jsx';
import { useMe } from '../../context/AuthContext.jsx';

export default function AdminProfile() {
  const { me, reload } = useMe();
  const [name, setName] = useState(me.name || '');
  const [saving, setSaving] = useState(false);
  const [status, setStatus] = useState('');
  const [error, setError] = useState('');

  useEffect(() => setName(me.name || ''), [me.name]);

  async function saveProfile(event) {
    event.preventDefault();
    const cleanName = name.trim();
    if (!cleanName) {
      setError('Enter your name to save your profile.');
      setStatus('');
      return;
    }
    setSaving(true);
    setError('');
    setStatus('');
    try {
      await api('/api/profile', { method: 'PUT', body: { name: cleanName } });
      await reload();
      setStatus('Profile information saved.');
    } catch (saveError) {
      setError(saveError.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="profile-page">
      <header className="profile-heading">
        <div className="profile-heading-icon"><ShieldCheck size={25} aria-hidden="true" /></div>
        <div>
          <p className="profile-eyebrow">INUA AI · Administrator workspace</p>
          <h1>Administrator profile</h1>
          <p>Manage your name and profile photo.</p>
        </div>
      </header>

      <section className="profile-overview profile-card profile-admin-overview" aria-label="Administrator profile overview">
        <div className="profile-identity">
          <ProfilePhotoUpload name={me.name} image={me.profile_image} onUploaded={reload} />
          <div>
            <h2>{me.name || 'Administrator'}</h2>
            <span className="profile-role"><ShieldCheck size={14} aria-hidden="true" />Administrator</span>
            <p className="profile-email">{me.email}</p>
          </div>
        </div>
        <p className="profile-muted">Your profile photo and name are saved to your account and will appear again when you sign in.</p>
      </section>

      <section className="profile-card profile-personal" aria-labelledby="admin-personal-heading">
        <div className="profile-section-heading">
          <span className="profile-icon-tile"><UserRound size={19} aria-hidden="true" /></span>
          <div>
            <h2 id="admin-personal-heading">Personal information</h2>
            <p>Update the name shown with your administrator account.</p>
          </div>
        </div>
        <form onSubmit={saveProfile}>
          <div className="profile-details">
            <div className="profile-detail-row">
              <UserRound size={17} aria-hidden="true" />
              <label className="profile-detail-label" htmlFor="admin-profile-name">Full name</label>
              <input
                id="admin-profile-name"
                autoComplete="name"
                maxLength={120}
                required
                value={name}
                onChange={(event) => setName(event.target.value)}
              />
            </div>
            <div className="profile-detail-row">
              <Mail size={17} aria-hidden="true" />
              <span className="profile-detail-label">Email</span>
              <strong>{me.email}</strong>
            </div>
          </div>
          <div className="profile-form-actions">
            <button className="profile-primary-button" type="submit" disabled={saving}>
              <Check size={16} aria-hidden="true" /> {saving ? 'Saving…' : 'Save changes'}
            </button>
          </div>
        </form>
        {error && <p className="profile-error" role="alert">{error}</p>}
        {status && <p className="profile-status" role="status">{status}</p>}
      </section>
    </div>
  );
}
