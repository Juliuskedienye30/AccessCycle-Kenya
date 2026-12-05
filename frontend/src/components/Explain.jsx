import React from 'react';
import {api} from '../api/client.js';
import useAI from '../hooks/useAI.js';
import Out from './AIOutput.jsx';

function Explain({jid}){const a=useAI();return <div className="card"><button className="btn o" disabled={a.b} onClick={()=>a.run(async()=>{const r=await api(`/api/jobs/${jid}/explain`);return r.text+(r.source==='rules'?'\n\n(Built from your profile and the job data.)':'')})}>✦ Explain this job to me</button><Out a={a}/></div>}

export default Explain;
