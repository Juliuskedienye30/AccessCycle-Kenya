function speak(t,lang){
  if(!('speechSynthesis' in window)){
    alert('Read-aloud is not supported in this browser.');
    return
  }
  speechSynthesis.cancel();
  const u=new SpeechSynthesisUtterance(t);
  u.lang=lang==='sw'?'sw-KE':'en-KE';
  const voices=speechSynthesis.getVoices?.()||[];
  const languagePrefix=u.lang.slice(0,2).toLowerCase();
  const matching=voices.filter(v=>(v.lang||'').toLowerCase().startsWith(languagePrefix));
  const pool=matching.length?matching:voices;
  const feminineName=/zira|female|samantha|victoria|karen|moira|tessa|susan|google.*female/i;
  u.voice=pool.find(v=>feminineName.test(v.name||''))||pool[0]||null;
  speechSynthesis.speak(u);
}
function mic(setter,lang){const R=window.SpeechRecognition||window.webkitSpeechRecognition;if(!R){alert('Speech input is not supported in this browser. Please type.');return}const r=new R();r.lang=lang==='sw'?'sw-KE':'en-KE';r.onresult=e=>setter(e.results[0][0].transcript);r.start()}
export {speak,mic};
