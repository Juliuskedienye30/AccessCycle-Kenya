import React from 'react';

function Out({a}){return <div aria-live="polite">{a.b&&<p role="status">INUA is working…</p>}{a.e&&<p className="err" role="alert">{a.e}</p>}{a.o&&<p style={{whiteSpace:'pre-wrap'}}>{a.o}</p>}</div>}

export default Out;
