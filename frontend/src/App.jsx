import React,{useEffect,useState,useCallback} from 'react';
import {Routes,Route,Navigate} from 'react-router-dom';
import {api,setToken,getToken} from './api/client.js';
import {Ctx} from './context/AuthContext.jsx';
import Pub from './layouts/PublicLayout.jsx';
import Shell from './layouts/AppShell.jsx';
import EmployerShell from './layouts/EmployerShell.jsx';
import AdminShell from './layouts/AdminShell.jsx';
import Public from './pages/public/Landing.jsx';
import Auth from './pages/public/AuthPage.jsx';
import Plain from './pages/public/StaticPage.jsx';
import VerifyCertificate from './pages/public/VerifyCertificate.jsx';
import ForgotPassword from './pages/public/ForgotPassword.jsx';
import ResetPassword from './pages/public/ResetPassword.jsx';

function App(){
  const[me,setMe]=useState(null);const[ready,setReady]=useState(false);
  const load=useCallback(()=>getToken()?api('/api/profile').then(setMe).catch(()=>{setToken(null);setMe(null)}).finally(()=>setReady(true)):setReady(true),[]);
  useEffect(()=>{load()},[load]);
  useEffect(()=>{const out=()=>setMe(null);window.addEventListener('inua:logout',out);return()=>window.removeEventListener('inua:logout',out)},[]);
  useEffect(()=>{const p=me?.prefs||{};const h=document.documentElement;h.dataset.hc=p.high_contrast?1:0;h.style.fontSize=p.large_text?'125%':'100%';h.lang=p.language==='sw'?'sw':'en'},[me]);
  if(!ready)return <p role="status">Loading…</p>;
  return <Ctx.Provider value={{me,reload:load,logout:()=>{setToken(null);setMe(null)}}}><a className="skip" href="#main">Skip to content</a>
  <Routes><Route path="/" element={<Pub><Public/></Pub>}/><Route path="/login" element={<Pub><Auth mode="login"/></Pub>}/><Route path="/register" element={<Pub><Auth mode="register"/></Pub>}/>
  <Route path="/how-it-works" element={<Pub><Plain title="How INUA works"><p>You tell INUA a goal. It reads your skills and preferences, finds matching jobs, shows the skill gap, recommends one lesson, helps you build a truthful CV, and lets you practise interviews. It never invents experience and never applies for you without your confirmation.</p></Plain></Pub>}/>
  <Route path="/accessibility" element={<Pub><Plain title="Accessibility"><p>INUA is built for keyboard and screen-reader use, with large text, high contrast, simple wording, read-aloud and optional voice input. Voice is never required. Sign-language translation is not available because no verified resources exist yet.</p></Plain></Pub>}/>
  <Route path="/privacy" element={<Pub><Plain title="Privacy"><p>INUA stores your account, skills, preferences, CV answers, learning progress and business answers so the app can remember you. Optional profile photos are saved with your account until changed or the account is deleted. Voice recordings are never stored by INUA; your browser may process speech under its own policy. Text you send to the AI assistant goes to the configured AI provider only when an administrator has set one up. Uploaded job images are analysed and not kept. Employers see only skills and match, never accessibility preferences.</p></Plain></Pub>}/><Route path="/contact" element={<Pub><Plain title="Contact">{import.meta.env.VITE_CONTACT_EMAIL?<p>Questions or accessibility problems? Email <a href={`mailto:${import.meta.env.VITE_CONTACT_EMAIL}`}>{import.meta.env.VITE_CONTACT_EMAIL}</a>.</p>:<p>Our contact address is being set up. Please check back soon.</p>}</Plain></Pub>}/><Route path="/verify/:code" element={<Pub><VerifyCertificate/></Pub>}/><Route path="/forgot" element={<Pub><ForgotPassword/></Pub>}/><Route path="/reset" element={<Pub><ResetPassword/></Pub>}/><Route path="/app/*" element={me?(me.role==='employer'?<Navigate to="/employer"/>:me.role==='admin'?<Navigate to="/admin"/>:<Shell/>):<Navigate to="/login"/>}/><Route path="/employer/*" element={me?.role==='employer'?<EmployerShell/>:<Navigate to={me?'/app':'/login'}/>}/><Route path="/admin/*" element={me?.role==='admin'?<AdminShell/>:<Navigate to={me?'/app':'/login'}/>}/></Routes></Ctx.Provider>}

export default App;
