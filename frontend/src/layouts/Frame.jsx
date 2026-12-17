import React from 'react';
import { NavLink } from 'react-router-dom';
import { useMe } from '../context/AuthContext.jsx';

/** Shared signed-in layout: sidebar on desktop, fixed bottom navigation on small screens, no footer. */
export default function Frame({ links, children, extra, signOutOnMobile, wide = false }) {
  const { logout } = useMe();
  const items = links.map((l) => <NavLink key={l.to} to={l.to} end={l.end}>{l.label}</NavLink>);
  return (
    <div className="shell">
      <nav className="side" aria-label="Main">
        <p className="logo"><img className="logo-img" src="/images/logo.svg" alt="" width="32" height="32" />INUA AI</p>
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
