import React,{useState} from 'react';
import Picture from '../../components/Picture.jsx';
import {Link,useNavigate} from 'react-router-dom';
import {api,setToken} from '../../api/client.js';
import {useMe} from '../../context/AuthContext.jsx';

function Auth({mode}){const nav=useNavigate();const{reload}=useMe();const[f,setF]=useState({email:'',password:'',name:'',role:new URLSearchParams(window.location.search).get('role')==='employer'?'employer':'individual'});const[err,setErr]=useState('');const[busy,setBusy]=useState(false);
  const submit=async e=>{e.preventDefault();setErr('');setBusy(true);try{const d=await api('/api/auth/'+mode,{method:'POST',body:f});setToken(d.token);await reload();nav('/app')}catch(x){setErr(x.message)}setBusy(false)};
  const u=k=>e=>setF({...f,[k]:e.target.value});
  return <main id="main" tabIndex={-1}><Picture slot="welcome" className="welcome-pic" /><h1>{mode==='login'?'Sign in':'Create your account'}</h1><form onSubmit={submit} className="card">
  {mode==='register'&&<><label htmlFor="n">Name</label><input id="n" value={f.name} onChange={u('name')} autoComplete="name"/><label htmlFor="r">I am</label><select id="r" value={f.role} onChange={u('role')}><option value="individual">An individual looking to learn, work or grow</option><option value="employer">An employer</option></select></>}
  <label htmlFor="e">Email</label><input id="e" type="email" required value={f.email} onChange={u('email')} autoComplete="email"/>
  <label htmlFor="p">Password (10+ characters)</label><input id="p" type="password" required minLength={10} value={f.password} onChange={u('password')} autoComplete={mode==='login'?'current-password':'new-password'}/>
  {err&&<p className="err" role="alert">{err}</p>}<p><button className="btn" disabled={busy}>{busy?'Please wait…':mode==='login'?'Sign in':'Create account'}</button></p>
  <p>{mode==='login'?<><Link to="/register">Create an account</Link> · <Link to="/forgot">Forgot password?</Link></>:<Link to="/login">I already have an account</Link>}</p></form></main>}

export default Auth;
