function speak(t,lang){
  if(!('speechSynthesis' in window)){alert('Read-aloud is not supported in this browser.');return}
  const synthesis=window.speechSynthesis;
  synthesis.cancel();
  const u=new SpeechSynthesisUtterance(t);
  u.lang=lang==='sw'?'sw-KE':'en-KE';
  const voices=synthesis.getVoices();
  const language=u.lang.split('-')[0];
  const matching=voices.filter(v=>v.lang.toLowerCase().startsWith(language));
  const exact=matching.find(v=>v.lang.toLowerCase()===u.lang.toLowerCase());
  const preferred=matching.find(v=>/female|woman|zira|samantha|victoria|karen|hazel|susan|eva/i.test(v.name));
  u.voice=exact||preferred||matching[0]||null;
  synthesis.speak(u);
}
function mic(setter,lang){const R=window.SpeechRecognition||window.webkitSpeechRecognition;if(!R){alert('Speech input is not supported in this browser. Please type.');return}const r=new R();r.lang=lang==='sw'?'sw-KE':'en-KE';r.onresult=e=>setter(e.results[0][0].transcript);r.start()}
export {speak,mic};
