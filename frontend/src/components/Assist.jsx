import React from 'react';
import {api} from '../api/client.js';
import useAI from '../hooks/useAI.js';
import Out from './AIOutput.jsx';

function Assist({text}){const a=useAI();const go=act=>a.run(async()=>(await api('/api/ai/assist',{method:'POST',body:{action:act,text}})).text);
  return <div className="card"><p className="note">Need a quick review? Ask INUA about these notes.</p><div className="row"><span aria-hidden="true">✦</span>{[['summarize','Summarize'],['simplify','Simplify'],['translate_sw','Kiswahili'],['translate_en','English'],['explain','Give an example']].map(([k,l])=><button key={k} className="chip" disabled={a.b} onClick={()=>go(k)}>{l}</button>)}</div><Out a={a}/></div>}

export default Assist;
