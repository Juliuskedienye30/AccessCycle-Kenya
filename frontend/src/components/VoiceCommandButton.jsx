import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../api/client.js';
import { useMe } from '../context/AuthContext.jsx';
import { listenOnce, matchCommand, voiceSupported } from '../hooks/voiceCommands.js';
import { speak } from '../hooks/useSpeech.js';

/** Say "open jobs", "read this page", "larger text", "go back" ... Works where the browser supports speech recognition. */
export default function VoiceCommandButton() {
  const { me, reload } = useMe();
  const navigate = useNavigate();
  const [status, setStatus] = useState('');
  const [busy, setBusy] = useState(false);
  const prefs = me.prefs || {};

  async function run(command) {
    if (command.type === 'go') navigate(command.to);
    else if (command.type === 'back') navigate(-1);
    else if (command.name === 'read') speak(document.getElementById('main')?.innerText || '', prefs.language);
    else if (command.name === 'stop') window.speechSynthesis?.cancel();
    else if (command.name === 'larger') { await api('/api/accessibility', { method: 'PUT', body: { large_text: true } }); await reload(); }
    else if (command.name === 'contrast') { await api('/api/accessibility', { method: 'PUT', body: { high_contrast: !prefs.high_contrast } }); await reload(); }
  }

  async function start() {
    setStatus('Listening…');
    setBusy(true);
    try {
      const heard = await listenOnce(prefs.language);
      const command = matchCommand(heard);
      if (!command) setStatus(`I heard “${heard}”, but I do not know that command. Try “open jobs”, “read this page” or “larger text”.`);
      else { setStatus(`Heard “${heard}”. ${command.say}`); await run(command); }
    } catch (e) {
      setStatus(e.message);
    }
    setBusy(false);
  }

  return (
    <div className="voicebar">
      <button className="btn o" onClick={start} disabled={busy || !voiceSupported()} aria-describedby="voice-help">🎤 Say a command</button>
      <span id="voice-help" className="note"> {voiceSupported() ? 'Try: “open jobs”, “read this page”, “larger text”, “go back”.' : 'Voice commands need a browser with speech recognition, such as Chrome.'}</span>
      <p role="status" aria-live="polite">{status}</p>
    </div>
  );
}
