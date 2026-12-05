import React from 'react';
import { useParams } from 'react-router-dom';
import { fmtDate } from '../../api/client.js';
import useLoad from '../../hooks/useLoad.js';

export default function VerifyCertificate() {
  const { code } = useParams();
  const [result] = useLoad('/api/certificates/' + code);
  return (
    <main id="main" tabIndex={-1}>
      <h1>Certificate check</h1>
      {result.loading && <p role="status">Checking…</p>}
      {result.error && <p className="err" role="alert">This certificate could not be verified. It may be wrong, altered or no longer valid.</p>}
      {result.data?.valid && (
        <div className="card" role="status">
          <p className="ok">Valid certificate</p>
          <p><b>{result.data.name}</b> passed the exam for <b>{result.data.module}</b> ({result.data.course}) with {result.data.score}% on {fmtDate(result.data.date)}.</p>
          <p className="note">Issued by INUA AI. Not an accredited qualification.</p>
        </div>
      )}
    </main>
  );
}
