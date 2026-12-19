import React from 'react';
import { NavLink } from 'react-router-dom';
import { useMe } from '../context/AuthContext.jsx';
import ProfileAvatar from '../components/ProfileAvatar.jsx';

/** Shared signed-in layout: sidebar on desktop, fixed bottom navigation on small screens, no footer. */
export default function Frame({ links, children, extra, signOutOnMobile, wide = false }) {
  const { me, logout } = useMe();
  const profileLink = me?.role === 'admin'
    ? '/admin/profile'
    : me?.role === 'employer' ? '/employer/company' : '/app/profile';
  const items = links.map((l) => <NavLink key={l.to} to={l.to} end={l.end}>{l.label}</NavLink>);
  return (
    <div className="shell">
      <nav className="side" aria-label="Main">
        <p className="logo"><img className="logo-img" src="/images/logo.svg" alt="" width="32" height="32" />INUA AI</p>
        <NavLink className="side-account" to={profileLink}>
          <ProfileAvatar name={me?.name} image={me?.profile_image} className="side-avatar" />
          <span className="side-account-info">
            <strong>{me?.name || 'Your profile'}</strong>
            <small>{me?.email}</small>
          </span>
        </NavLink>
        {items}
        <button className="btn o" onClick={logout}>Sign out</button>
      </nav>
      <main id="main" tabIndex={-1} className={wide ? 'wide' : undefined}>{children}</main>
      <nav className="bot" aria-label="Quick">
        {items}
        {signOutOnMobile && <button className="chip" onClick={logout}>Sign out</button>}
      </nav>
      {extra}
    </div>
  );
}
