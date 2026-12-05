import React, { useState } from 'react';
import { api } from '../api/client.js';
import { useMe } from '../context/AuthContext.jsx';

const PRESETS = [
  ['Listening mode', 'Answers are read aloud, in short steps', { audio_enabled: true, output_mode: 'audio', text_to_speech: true, step_by_step: true }],
  ['Easy reading mode', 'Simple words, bigger text, fewer items', { simple_language: true, large_text: true, step_by_step: true, reduce_scrolling: true }],
  ['Fewer taps mode', 'Speak instead of typing, less scrolling', { speech_to_text: true, input_mode: 'speaking', reduce_typing: true, reduce_scrolling: true }],
];

// [key, label, extra values saved together with the toggle]
const TOGGLES = [
  ['audio_enabled', 'I prefer listening', (on) => ({ output_mode: on ? 'audio' : 'text' })],
  ['speech_to_text', 'I prefer speaking to typing', (on) => ({ input_mode: on ? 'speaking' : 'typing' })],
  ['simple_language', 'Simple explanations'],
  ['large_text', 'Larger text'],
  ['high_contrast', 'High contrast'],
  ['reduce_typing', 'Reduce typing'],
  ['reduce_scrolling', 'Reduce scrolling (show fewer items at a time)'],
  ['step_by_step', 'Step-by-step guidance'],
  ['image_description', 'Describe images for me'],
  ['captions', 'Show captions for audio'],
  ['keyboard_navigation', 'I use the keyboard'],
  ['sign_language_mode', 'I use sign language'],
];

/** "How would you like INUA to work for you?" Preferences are saved immediately and applied across the app and the AI. */
export default function PreferencesForm() {
  const { me, reload } = useMe();
  const prefs = me.prefs || {};
  const [error, setError] = useState('');

  async function save(values) {
    setError('');
    try {
      await api('/api/accessibility', { method: 'PUT', body: values });
      await reload();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <section className="card" aria-labelledby="pref-h">
      <h2 id="pref-h">How would you like INUA to work for you?</h2>
      <p className="note">These are preferences, not labels. You can change them at any time.</p>
      <h3>Quick start: choose a mode</h3>
      <div className="row">
        {PRESETS.map(([name, hint, values]) => (
          <button key={name} className="btn o" onClick={() => save(values)} title={hint}>{name}<br /><small>{hint}</small></button>
        ))}
      </div>
      <h3>Fine-tune</h3>
      <div className="row">
        {TOGGLES.map(([key, label, extra]) => (
          <button key={key} className="chip" aria-pressed={!!prefs[key]} onClick={() => save({ [key]: !prefs[key], ...(extra ? extra(!prefs[key]) : {}) })}>{label}</button>
        ))}
      </div>
      <label htmlFor="lang">Language</label>
      <select id="lang" value={prefs.language || 'en'} onChange={(e) => save({ language: e.target.value })}>
        <option value="en">English</option>
        <option value="sw">Kiswahili (AI replies; the menus stay in English)</option>
      </select>
      {prefs.sign_language_mode && <p className="note">No verified Kenyan Sign Language resources are available yet, so INUA offers captions, text and read-aloud instead. It does not translate sign language.</p>}
      <p role="alert" className="err">{error}</p>
    </section>
  );
}
