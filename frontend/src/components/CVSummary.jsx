import React from 'react';
import {api} from '../api/client.js';
import useAI from '../hooks/useAI.js';
import Out from './AIOutput.jsx';

function CVSummary(){const a=useAI();return <div className="card"><button className="btn o" disabled={a.b} onClick={()=>a.run(async()=>{const r=await api('/api/career/cv/summary',{method:'POST'});return r.summary+'\n\n'+r.note})}>✦ Draft a summary from my answers</button><Out a={a}/></div>}

export default CVSummary;
