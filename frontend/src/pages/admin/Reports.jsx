import React from 'react';
import { api } from '../../api/client.js';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';

export default function Reports() {
  const [reports, retry] = useLoad('/api/admin/reports');
  const resolve = async (r, action) => { await api(`/api/admin/reports/${r.id}/resolve`, { method: 'POST', body: { action } }); retry(); };
  return (
    <>
      <h1>Reports</h1>
      <State s={reports} retry={retry}>
        {(d) => d.reports.length === 0 ? <p>No open reports.</p> : d.reports.map((r) => (
          <div className="card" key={r.id}>
            <b>{r.job}</b>
            <p>{r.reason}</p>
            <div className="row">
              <button className="btn" onClick={() => resolve(r, 'unpublish')}>Unpublish job</button>
              <button className="btn o" onClick={() => resolve(r, 'dismiss')}>Dismiss report</button>
            </div>
          </div>
        ))}
      </State>
    </>
  );
}
