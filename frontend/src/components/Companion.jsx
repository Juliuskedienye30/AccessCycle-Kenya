import React,{useEffect,useRef,useState} from 'react';
import {useNavigate} from 'react-router-dom';
import {api,apiForm} from '../api/client.js';
import {useMe} from '../context/AuthContext.jsx';
import {speak,mic} from '../hooks/useSpeech.js';
import Markdown from './Markdown.jsx';

const STORAGE='inua-companion-chats';
function readChats(){try{return JSON.parse(localStorage.getItem(STORAGE)||'[]')}catch{return[]}}
function makeId(){return globalThis.crypto?.randomUUID?.()||String(Date.now())}

function Companion(){const{me}=useMe();const[open,setOpen]=useState(false);const[t,setT]=useState('');const[busy,setBusy]=useState(false);const nav=useNavigate();const[img,setImg]=useState('');const[chats,setChats]=useState(readChats);const[current,setCurrent]=useState(()=>chats[0]?.id||makeId());const log=chats.find(c=>c.id===current)?.messages||[];const speakTimer=useRef();
useEffect(()=>{localStorage.setItem(STORAGE,JSON.stringify(chats))},[chats]);
useEffect(()=>{if(!open)return;const k=e=>{if(e.key==='Escape'){setOpen(false);document.getElementById('fab')?.focus()}};document.addEventListener('keydown',k);return()=>document.removeEventListener('keydown',k)},[open]);
useEffect(()=>()=>clearTimeout(speakTimer.current),[]);
const updateLog=(updater)=>setChats(prev=>{const existing=prev.find(c=>c.id===current);const messages=updater(existing?.messages||[]);const title=(messages.find(m=>m.me)?.me||'New chat').slice(0,60);return [{id:current,title,messages,updated:Date.now()},...prev.filter(c=>c.id!==current)]});
const newChat=()=>{setCurrent(makeId());setT('')};
  const upload=async e=>{const f=e.target.files[0];if(!f)return;setImg('Analyzing your image…');const fd=new FormData();fd.append('image',f);try{const r=await apiForm('/api/ai/image',fd);updateLog(l=>[...l,{ai:`${r.extracted}\n\nSkills asked for: ${r.requirements.join(', ')||'none found'}. You have: ${r.matched.join(', ')||'none'}. Gap: ${r.gap.join(', ')||'none'}.`,next:r.next}]);setImg('')}catch(x){setImg('');updateLog(l=>[...l,{err:x.message}])}};
  const ask=async m=>{if(!m.trim())return;setBusy(true);updateLog(l=>[...l,{me:m}]);setT('');try{const r=await api('/api/ai/chat',{method:'POST',body:{message:m,history:log.slice(-6).map(x=>x.me?{role:'user',content:x.me}:x.ai?{role:'assistant',content:x.ai}:null).filter(Boolean)}});updateLog(l=>[...l,{ai:r.message,next:r.next,tools:r.tools_used}]);if(me.prefs?.output_mode==='audio')speak(r.message,me.prefs?.language)}catch(e){updateLog(l=>[...l,{err:e.message}])}setBusy(false)};
  return <><button id="fab" className="btn fab" aria-expanded={open} aria-controls="comp" onClick={()=>setOpen(!open)}>✦ {open?'Close':'Ask INUA'}</button>
  {open&&<section id="comp" className="sheet" aria-label="INUA companion" onKeyDown={e=>{if(e.key==='Escape'){setOpen(false);document.getElementById('fab')?.focus()}}}>
  <div className="row" style={{justifyContent:'space-between'}}><button className="btn o" onClick={newChat}>+ New chat</button></div>
  <nav aria-label="Saved chats">{chats.filter(c=>c.messages?.length).slice(0,8).map(c=><button key={c.id} className="chip" onClick={()=>setCurrent(c.id)}>{c.title}</button>)}</nav>
  <section role="region" aria-label="Today"><div id="chat-messages" aria-label="Chat messages" aria-live="polite">{log.map((m,i)=>m.me?<article key={i}><b>You: {m.me}</b></article>:m.ai?<article key={i} tabIndex={0} onMouseEnter={()=>{clearTimeout(speakTimer.current);speakTimer.current=setTimeout(()=>speak(m.ai,me.prefs?.language),700)}} onMouseLeave={()=>clearTimeout(speakTimer.current)} onFocus={()=>speak(m.ai,me.prefs?.language)}><Markdown source={m.ai}/>{m.tools?.length>0&&<span className="note"> (INUA used: {m.tools.join(', ')})</span>}{m.next&&<button className="btn o" onClick={()=>nav(m.next.type==='learn'?'/app/learn':m.next.type==='add_skills'?'/app/profile':'/app/'+(m.next.type==='business'?'grow':m.next.type==='prepare_cv'?'cv':m.next.type))}>Go</button>}<button className="chip" onClick={()=>speak(m.ai,me.prefs?.language)} aria-label="Read aloud">🔊</button></article>:<p key={i} className="err">{m.err}</p>)}{busy&&<p role="status">Thinking…</p>}</div></section>
  <div className="row">{['What next?','Simplify','Explain in Kiswahili','I need a remote job'].map(q=><button key={q} className="chip" onClick={()=>ask(q)}>{q}</button>)}</div>
  <label htmlFor="up">Upload a job poster (PNG, JPEG, WebP, up to 4 MB)</label><input id="up" type="file" accept="image/png,image/jpeg,image/webp" onChange={upload}/><p role="status">{img}</p><label htmlFor="ci" className="sr">Message</label><textarea id="ci" rows={2} value={t} onChange={e=>setT(e.target.value)}/><div className="row" style={{marginTop:6}}><button className="btn o" onClick={()=>mic(setT,me.prefs?.language)}>🎤</button><button className="btn" onClick={()=>ask(t)} disabled={busy}>Send</button></div></section>}</>}

export default Companion;
