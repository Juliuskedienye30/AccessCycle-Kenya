import React from 'react';
import { api } from '../../api/client.js';
import { useMe } from '../../context/AuthContext.jsx';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';

export default function Users() {
  const { me } = useMe();
  const [users, retry] = useLoad('/api/admin/users');
  const toggle = async (u) => { await api(`/api/admin/users/${u.id}/active`, { method: 'POST', body: { active: !u.active } }); retry(); };
  return (
    <>
      <h1>Users</h1>
      <State s={users} retry={retry}>
        {(d) => d.users.map((u) => (
          <div className="card" key={u.id}>
            {u.email} · <span className="tag">{u.role}</span> · {u.active ? 'active' : <b className="err">suspended</b>}
            {u.email !== me.email && <p><button className="btn o" onClick={() => toggle(u)}>{u.active ? 'Suspend' : 'Restore'}</button></p>}
          </div>
        ))}
      </State>
    </>
  );
}
