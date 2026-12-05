import React from 'react';

const State=({s,retry,children})=>s.loading?<p role="status">Loading…</p>:s.error?<div className="card"><p className="err" role="alert">{s.error}</p><button className="btn" onClick={retry}>Try again</button></div>:children(s.data);

export default State;
