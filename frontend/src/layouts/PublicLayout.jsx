import React,{useEffect,useRef,useState} from 'react';
import {Link} from 'react-router-dom';
import {useMe} from '../context/AuthContext.jsx';

function Pub({children}){const[o,setO]=useState(false);const{me}=useMe();const menuButton=useRef(null);
  useEffect(()=>{if(!o)return;const close=e=>{if(e.key==='Escape'){setO(false);menuButton.current?.focus()}};window.addEventListener('keydown',close);return()=>window.removeEventListener('keydown',close)},[o]);
  return <><header className="pnav"><div className="pnav-in container"><Link to="/" className="logo logo-link">INUA AI</Link>
  <nav aria-label="Main" className={'plinks'+(o?' open':'')} id="plinks"><Link to="/how-it-works" onClick={()=>setO(false)}>How it works</Link><Link to="/accessibility" onClick={()=>setO(false)}>Accessibility</Link>{!me&&<Link className="onlym" to="/login" onClick={()=>setO(false)}>Sign in</Link>}</nav>
  <div className="row">{me?<Link className="btn" to="/app">Open INUA</Link>:<><Link className="btn o si" to="/login">Sign in</Link><Link className="btn" to="/register">Get started</Link></>}<button ref={menuButton} className="btn o menu" aria-expanded={o} aria-controls="plinks" onClick={()=>setO(!o)}>Menu</button></div></div></header>{children}
  <footer className="pfoot"><div className="container pfoot-in"><div><p className="logo">INUA AI</p><p>Learn. Work. Grow.</p></div><nav aria-label="Footer"><Link to="/how-it-works">How it works</Link><Link to="/accessibility">Accessibility</Link><Link to="/privacy">Privacy</Link><Link to="/contact">Contact</Link></nav><p className="note">Sign-language translation is not available yet. Text, simple language and read-aloud are. Voice input is optional.</p></div></footer></>}

export default Pub;
