import React from 'react';
import { NavLink } from 'react-router-dom';
import { useMe } from '../context/AuthContext.jsx';

/** Shared signed-in layout: sidebar on desktop, fixed bottom navigation on small screens, no footer. */
export default function Frame({ links, children, extra }) {
  const { logout } = useMe();
  const items = links.map((l) => <NavLink key={l.to} to={l.to} end={l.end}>{l.label}</NavLink>);
  return (
    <div className="shell">
      <nav className="side" aria-label="Main">
        <p className="logo">INUA AI</p>
        {items}
        <button className="btn o" onClick={logout}>Sign out</button>
      </nav>
      <main id="main" tabIndex={-1}>{children}</main>
      <nav className="bot" aria-label="Quick">
        <div className="bot-links">{items}</div>
        <button className="chip bot-signout" onClick={logout}>Sign out</button>
      </nav>
      {extra}
    </div>
  );
}
