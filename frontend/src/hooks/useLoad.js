import React,{useEffect,useState,useCallback} from 'react';
import {api} from '../api/client.js';

function useLoad(path,deps=[]){const[s,set]=useState({loading:true});const run=useCallback(()=>{set({loading:true});api(path).then(d=>set({data:d})).catch(e=>set({error:e.message}))},[path]);useEffect(run,[run,...deps]);return[s,run]}

export default useLoad;
