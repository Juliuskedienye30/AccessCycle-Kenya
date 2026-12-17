import React, { useState } from 'react';
import {
  BookOpen, Captions, Check, Eye, Hand, Headphones, Image, Keyboard,
  Mic, MousePointerClick, Type, Volume2,
} from 'lucide-react';
import { api } from '../api/client.js';
import { useMe } from '../context/AuthContext.jsx';

const MODES = [
  {
    name: 'Listening mode',
    description: 'Answers can be read aloud, with clear steps.',
    Icon: Headphones,
    values: { audio_enabled: true, text_to_speech: true, output_mode: 'audio', step_by_step: true },
    active: (prefs) => prefs.output_mode === 'audio' || prefs.audio_enabled,
  },
  {
    name: 'Easy reading mode',
    description: 'Use simpler language, larger text and less scrolling.',
    Icon: BookOpen,
    values: { simple_language: true, large_text: true, step_by_step: true, reduce_scrolling: true },
    active: (prefs) => prefs.simple_language && prefs.large_text,
  },
  {
    name: 'Fewer taps mode',
    description: 'Use speech input and reduce typing and scrolling.',
    Icon: Mic,
    values: { speech_to_text: true, input_mode: 'speaking', reduce_typing: true, reduce_scrolling: true },
    active: (prefs) => prefs.speech_to_text || prefs.input_mode === 'speaking',
  },
];

const PREFERENCES = [
  { key: 'audio_enabled', label: 'Prefer listening', Icon: Volume2, enabled: (prefs) => prefs.audio_enabled || prefs.output_mode === 'audio', values: (on) => ({ text_to_speech: on, output_mode: on ? 'audio' : 'text' }) },
  { key: 'speech_to_text', label: 'Prefer speaking to typing', Icon: Mic, enabled: (prefs) => prefs.speech_to_text || prefs.input_mode === 'speaking', values: (on) => ({ input_mode: on ? 'speaking' : 'typing' }) },
  { key: 'simple_language', label: 'Simple explanations', Icon: BookOpen },
  { key: 'large_text', label: 'Larger text', Icon: Type },
  { key: 'high_contrast', label: 'High contrast', Icon: Eye },
  { key: 'reduce_typing', label: 'Reduce typing', Icon: MousePointerClick },
  { key: 'reduce_scrolling', label: 'Reduce scrolling', Icon: Hand },
  { key: 'step_by_step', label: 'Step-by-step guidance', Icon: Check },
  { key: 'image_description', label: 'Describe images', Icon: Image },
  { key: 'captions', label: 'Captions for audio', Icon: Captions },
  { key: 'keyboard_navigation', label: 'Keyboard navigation', Icon: Keyboard },
  { key: 'sign_language_mode', label: 'Sign-language preference', Icon: Hand },
];

/** Preferences are saved through the existing accessibility API and applied across the app. */
export default function PreferencesForm() {
  const { me, reload } = useMe();
  const prefs = me.prefs || {};
  const [error, setError] = useState('');
  const [status, setStatus] = useState('');
  const [saving, setSaving] = useState(false);

  async function save(values) {
    setError('');
    setStatus('');
    setSaving(true);
    try {
      await api('/api/accessibility', { method: 'PUT', body: values });
      await reload();
      setStatus('Preferences saved.');
    } catch (saveError) {
      setError(saveError.message);
    } finally {
      setSaving(false);
    }
  }

  function togglePreference(preference) {
    const enabled = !Boolean(prefs[preference.key]);
    return save({
      [preference.key]: enabled,
      ...(preference.values ? preference.values(enabled) : {}),
    });
  }

  return (
    <section className="profile-card profile-preferences" aria-labelledby="preferences-heading">
      <div className="profile-section-heading">
        <span className="profile-icon-tile"><Hand size={20} aria-hidden="true" /></span>
        <div>
          <h2 id="preferences-heading">Accessibility &amp; experience</h2>
          <p>Choose how you want INUA to work for you.</p>
        </div>
        {status && <span className="profile-saved"><Check size={14} aria-hidden="true" /> Saved</span>}
      </div>

      <div className="profile-mode-grid" aria-label="Quick experience modes">
        {MODES.map(({ name, description, Icon, values, active }) => {
          const selected = Boolean(active(prefs));
          return (
            <button
              type="button"
              key={name}
              className={selected ? 'profile-mode-card selected' : 'profile-mode-card'}
              aria-pressed={selected}
              onClick={() => save(values)}
              disabled={saving}
            >
              <span className="profile-mode-icon"><Icon size={25} aria-hidden="true" /></span>
              {selected && <span className="profile-mode-check"><Check size={13} aria-hidden="true" /></span>}
              <strong>{name}</strong>
              <span>{description}</span>
              {selected && <small>Selected</small>}
            </button>
          );
        })}
      </div>

      <div className="profile-preference-details">
        <h3>Fine-tune your experience</h3>
        <div className="profile-preference-grid">
          {PREFERENCES.map(({ key, label, Icon, enabled, values }) => {
            const selected = Boolean(enabled ? enabled(prefs) : prefs[key]);
            return (
              <button
                type="button"
                key={key}
                className={selected ? 'profile-preference-toggle active' : 'profile-preference-toggle'}
                aria-pressed={selected}
                onClick={() => togglePreference({ key, values })}
                disabled={saving}
              >
                <Icon size={15} aria-hidden="true" />
                <span>{label}</span>
                <span className="profile-toggle-indicator" aria-hidden="true">{selected ? <Check size={12} /> : null}</span>
              </button>
            );
          })}
        </div>
        <label className="profile-language">
          <span>Language</span>
          <select
            value={prefs.language || 'en'}
            onChange={(event) => save({ language: event.target.value })}
            disabled={saving}
          >
            <option value="en">English</option>
            <option value="sw">Kiswahili (AI replies; menus stay in English)</option>
          </select>
        </label>
      </div>
      {prefs.sign_language_mode && (
        <p className="profile-preference-note">
          Sign-language translation is not available yet. INUA can use text, captions and read-aloud.
        </p>
      )}
      {error && <p className="profile-error" role="alert">{error}</p>}
      <p className="sr" role="status" aria-live="polite">{status}</p>
    </section>
  );
}
