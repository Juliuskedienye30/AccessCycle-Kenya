import React from 'react';
import Markdown from './Markdown.jsx';

function Out({a}){return <div aria-live="polite">{a.b&&<p role="status">INUA is working…</p>}{a.e&&<p className="err" role="alert">{a.e}</p>}{a.o&&<Markdown source={a.o}/>}</div>}

export default Out;
