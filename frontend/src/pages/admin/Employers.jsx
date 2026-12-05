import React from 'react';
import { api } from '../../api/client.js';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';

export default function Employers() {
  const [list, retry] = useLoad('/api/admin/employers');
  const verify = async (e) => { await api(`/api/admin/employers/${e.id}/verify`, { method: 'POST', body: { verified: !e.verified } }); retry(); };
  return (
    <>
      <h1>Employers</h1>
      <p className="note">Verified employers publish jobs without review. Verify only after checking the organisation is real.</p>
      <State s={list} retry={retry}>
        {(d) => d.employers.length === 0 ? <p>No employers yet.</p> : d.employers.map((e) => (
          <div className="card" key={e.id}>
            <b>{e.company || e.email}</b> · {e.email} · {e.jobs} jobs · {e.verified ? <span className="ok">verified</span> : 'not verified'}
            <p><button className="btn o" onClick={() => verify(e)}>{e.verified ? 'Remove verification' : 'Verify employer'}</button></p>
          </div>
        ))}
      </State>
    </>
  );
}
