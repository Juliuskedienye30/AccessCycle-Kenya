import React, { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { fmtDate } from '../../api/client.js';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';

/** Printable certificate. It can be verified by anyone with the link below it. */
export default function Certificate() {
  const { mid } = useParams();
  const [cert, retry] = useLoad(`/api/curriculum/modules/${mid}/certificate`);
  const [copyStatus, setCopyStatus] = useState('');

  async function copyLink(link) {
    setCopyStatus('');
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(link);
      } else {
        const field = document.createElement('textarea');
        field.value = link;
        field.setAttribute('readonly', '');
        field.style.position = 'fixed';
        field.style.opacity = '0';
        document.body.appendChild(field);
        try {
          field.select();
          if (!document.execCommand('copy')) throw new Error('Clipboard copy was not available');
        } finally {
          field.remove();
        }
      }
      setCopyStatus('Verification link copied.');
    } catch {
      setCopyStatus('Could not copy the link. Select and copy the verification URL above.');
    }
  }

  return (
    <State s={cert} retry={retry}>
      {(c) => {
        const link = `${window.location.origin}/verify/${c.code}`;
        return (
          <>
            <p className="noprint"><Link className="backlink" to="/app/learn">← Back to Learn</Link></p>
            <article className="certificate" aria-label="Certificate of completion">
              <p className="logo">INUA AI</p>
              <h1>Certificate of completion</h1>
              <p>This certifies that</p>
              <p className="cert-name">{c.name || 'Learner'}</p>
              <p>passed the exam for</p>
              <p><b>Module {c.module_number}: {c.module}</b><br />{c.course} · score {c.score}% · {fmtDate(c.date)}</p>
              <p className="note">Verify this certificate: {link}</p>
              <p className="note">Issued by INUA AI for completing this module. It is not an accredited qualification.</p>
            </article>
            {!c.name && <p className="noprint">Add your name in <Link to="/app/profile">Profile</Link> so it appears on the certificate, then reload this page.</p>}
            <div className="row noprint">
              <button className="btn" onClick={() => window.print()}>Print or save as PDF</button>
              <button className="btn o" onClick={() => copyLink(link)}>Copy verification link</button>
            </div>
            <p className="noprint" role="status" aria-live="polite">{copyStatus}</p>
          </>
        );
      }}
    </State>
  );
}
