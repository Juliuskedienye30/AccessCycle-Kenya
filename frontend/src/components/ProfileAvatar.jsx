import React from 'react';

function initials(name) {
  const parts = (name || '').trim().split(/\s+/).filter(Boolean);
  return parts.length ? parts.slice(0, 2).map((part) => part[0].toUpperCase()).join('') : 'IN';
}

export default function ProfileAvatar({ name, image, className = '' }) {
  return (
    <span className={`profile-avatar ${className}`.trim()} aria-hidden="true">
      {image ? <img src={image} alt="" /> : initials(name)}
    </span>
  );
}
