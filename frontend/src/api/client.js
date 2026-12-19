// VITE_API_URL empty = the API lives at the same address as the website (production). Development sets it in .env.
const BASE=import.meta.env.VITE_API_URL??'http://localhost:5000';
export const getToken=()=>{try{return localStorage.getItem('inua_token')}catch{return null}};
export const setToken=t=>{try{t?localStorage.setItem('inua_token',t):localStorage.removeItem('inua_token')}catch{}};
export async function api(path,{method='GET',body}={}){
  let r;try{r=await fetch(BASE+path,{method,headers:{'Content-Type':'application/json',...(getToken()?{Authorization:'Bearer '+getToken()}:{})},body:body?JSON.stringify(body):undefined})}
  catch{throw Object.assign(new Error('Cannot reach the server. Check your connection and try again.'),{status:0})}
  const d=await r.json().catch(()=>({}));if(r.status===401&&getToken()){setToken(null);window.dispatchEvent(new Event('inua:logout'))}if(!r.ok)throw Object.assign(new Error(d.error||'Something went wrong'),{status:r.status});return d}
export async function apiForm(path,form){let r;try{r=await fetch(BASE+path,{method:'POST',headers:getToken()?{Authorization:'Bearer '+getToken()}:{},body:form})}catch{throw new Error('Cannot reach the server. Check your connection and try again.')}
  const d=await r.json().catch(()=>({}));if(r.status===401&&getToken()){setToken(null);window.dispatchEvent(new Event('inua:logout'))}if(!r.ok)throw Object.assign(new Error(d.error||'Something went wrong'),{status:r.status});return d}
export const fmtDate=s=>{const d=new Date(s);return isNaN(d)?s:d.toLocaleDateString('en-KE',{day:'numeric',month:'short',year:'numeric'})};
