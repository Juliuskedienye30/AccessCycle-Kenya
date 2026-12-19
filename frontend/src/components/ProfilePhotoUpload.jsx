import React, { useRef, useState } from 'react';
import { Camera } from 'lucide-react';
import { apiForm } from '../api/client.js';
import ProfileAvatar from './ProfileAvatar.jsx';

const MAX_FILE_SIZE = 2 * 1024 * 1024;

export default function ProfilePhotoUpload({ name, image, onUploaded }) {
  const input = useRef(null);
  const [saving, setSaving] = useState(false);
  const [status, setStatus] = useState('');
  const [error, setError] = useState('');

  async function upload(event) {
    const file = event.target.files?.[0];
    event.target.value = '';
    if (!file) return;
    setStatus('');
    setError('');
    if (file.size > MAX_FILE_SIZE) {
      setError('Choose an image smaller than 2 MB.');
      return;
    }

    const form = new FormData();
    form.append('image', file);
    setSaving(true);
    try {
      await apiForm('/api/profile/image', form);
      await onUploaded();
      setStatus('Profile photo saved.');
    } catch (uploadError) {
      setError(uploadError.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="profile-photo-control">
      <button
        className="profile-photo-button"
        type="button"
        onClick={() => input.current?.click()}
        disabled={saving}
        aria-label={image ? 'Change profile photo' : 'Upload profile photo'}
      >
        <ProfileAvatar name={name} image={image} />
        <span><Camera size={14} aria-hidden="true" />{saving ? 'Saving…' : image ? 'Change photo' : 'Upload photo'}</span>
      </button>
      <input
        ref={input}
        className="profile-photo-input"
        type="file"
        accept="image/png,image/jpeg,image/webp"
        aria-label="Profile photo file"
        onChange={upload}
      />
      {error && <p className="profile-error" role="alert">{error}</p>}
      {status && <p className="profile-status" role="status">{status}</p>}
    </div>
  );
}
