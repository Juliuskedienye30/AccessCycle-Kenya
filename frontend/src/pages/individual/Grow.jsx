import React,{useState} from 'react';
import {api} from '../../api/client.js';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';

function Grow(){const Q={what:'What are you selling?',who:'Who might buy it?',where:'Where will you sell?',cost:'What does it cost you to make one? (KES, number)',price:'How much will you charge? (KES, number)',marketing:'How will customers find you?'};
  const[s,run]=useLoad('/api/business/plan');const[p,setP]=useState(null);const[v,setV]=useState('');const[err,setErr]=useState('');const[k,setK]=useState('what');
  return <><h1>Grow a business</h1><State s={s} retry={run}>{init=>{const pl=p||init;const nk=pl.complete?null:(pl.next_question||k);return nk?<div className="card"><label htmlFor="b">{Q[nk]}</label><input id="b" value={v} onChange={e=>setV(e.target.value)}/>{err&&<p className="err">{err}</p>}<p><button className="btn" disabled={!v.trim()} onClick={async()=>{try{const r=await api('/api/business/plan',{method:'PUT',body:{[nk]:v}});setP(r);setV('');setErr('')}catch(e){setErr(e.message)}}}>Next</button></p></div>:
  <div className="card"><h2>Your plan</h2><p><b>Idea:</b> {pl.idea}</p><p><b>Customer:</b> {pl.customer}</p><p><b>Price:</b> KES {pl.pricing.price} (profit per item KES {pl.pricing.profit_per_item}) {pl.pricing.warning&&<span className="err">{pl.pricing.warning}</span>}</p><p><b>Marketing:</b> {pl.marketing}</p><h2>30-day plan</h2><ol>{pl.actions_30_days.map(a=><li key={a}>{a}</li>)}</ol></div>}}</State></>}

export default Grow;
