import React,{useState} from 'react';

function useAI(){const[o,setO]=useState('');const[e,setE]=useState('');const[b,setB]=useState(false);
  const run=async f=>{setB(true);setE('');setO('');try{setO(await f())}catch(x){setE(x.message)}setB(false)};return{o,e,b,run}}

export default useAI;
