import React, { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api, apiForm } from '../api/client.js';
import { useMe } from '../context/AuthContext.jsx';
import { speak, mic } from '../hooks/useSpeech.js';
import Markdown from './Markdown.jsx';

const STORAGE = 'inua-companion-chats';

function readChats() {
  try {
    const chats = JSON.parse(localStorage.getItem(STORAGE) || '[]');
    return Array.isArray(chats) ? chats : [];
  } catch {
    return [];
  }
}

function makeId() {
  return globalThis.crypto?.randomUUID?.() || `${Date.now()}-${Math.random()}`;
}

function Companion() {
  const { me } = useMe();
  const [open, setOpen] = useState(false);
  const [text, setText] = useState('');
  const [busy, setBusy] = useState(false);
  const [imageStatus, setImageStatus] = useState('');
  const [storageError, setStorageError] = useState('');
  const [chats, setChats] = useState(readChats);
  const [current, setCurrent] = useState(() => chats[0]?.id || makeId());
  const speakTimer = useRef();
  const navigate = useNavigate();
  const log = chats.find((chat) => chat.id === current)?.messages || [];

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE, JSON.stringify(chats));
      setStorageError('');
    } catch {
      setStorageError('Chat history could not be saved in this browser.');
    }
  }, [chats]);

  useEffect(() => {
    if (!open) return undefined;
    const onKeyDown = (event) => {
      if (event.key === 'Escape') {
        setOpen(false);
        document.getElementById('fab')?.focus();
      }
    };
    document.addEventListener('keydown', onKeyDown);
    return () => document.removeEventListener('keydown', onKeyDown);
  }, [open]);

  useEffect(() => {
    const openCompanion = () => setOpen(true);
    window.addEventListener('inua:open-companion', openCompanion);
    return () => window.removeEventListener('inua:open-companion', openCompanion);
  }, []);

  useEffect(() => () => clearTimeout(speakTimer.current), []);

  function updateLog(updater) {
    setChats((previous) => {
      const existing = previous.find((chat) => chat.id === current);
      const messages = updater(existing?.messages || []);
      const title = (messages.find((message) => message.me)?.me || 'New chat').slice(0, 60);
      return [{ id: current, title, messages, updated: Date.now() }, ...previous.filter((chat) => chat.id !== current)];
    });
  }

  function newChat() {
    setCurrent(makeId());
    setText('');
  }

  async function upload(event) {
    const file = event.target.files[0];
    if (!file) return;
    setImageStatus('Analyzing your image…');
    const form = new FormData();
    form.append('image', file);
    try {
      const result = await apiForm('/api/ai/image', form);
      updateLog((messages) => [...messages, {
        ai: `${result.extracted}\n\nSkills asked for: ${result.requirements.join(', ') || 'none found'}. You have: ${result.matched.join(', ') || 'none'}. Gap: ${result.gap.join(', ') || 'none'}.`,
        next: result.next,
      }]);
      setImageStatus('');
    } catch (error) {
      setImageStatus(error.message);
    } finally {
      event.target.value = '';
    }
  }

  async function ask(message) {
    if (!message.trim() || busy) return;
    setBusy(true);
    updateLog((messages) => [...messages, { me: message }]);
    setText('');
    try {
      const result = await api('/api/ai/chat', {
        method: 'POST',
        body: {
          message,
          history: log.slice(-6).map((entry) => (
            entry.me
              ? { role: 'user', content: entry.me }
              : entry.ai
                ? { role: 'assistant', content: entry.ai }
                : null
          )).filter(Boolean),
        },
      });
      updateLog((messages) => [...messages, {
        ai: result.message,
        next: result.next,
        tools: result.tools_used,
      }]);
      if (me.prefs?.output_mode === 'audio') speak(result.message, me.prefs?.language);
    } catch (error) {
      updateLog((messages) => [...messages, { err: error.message }]);
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <button id="fab" className="btn fab" aria-expanded={open} aria-controls="comp" onClick={() => setOpen(!open)}>
        ✦ {open ? 'Close' : 'Ask INUA'}
      </button>
      {open && (
        <section
          id="comp"
          className="sheet"
          aria-label="INUA companion"
          onKeyDown={(event) => {
            if (event.key === 'Escape') {
              setOpen(false);
              document.getElementById('fab')?.focus();
            }
          }}
        >
          <div className="row" style={{ justifyContent: 'space-between' }}>
            <button type="button" className="btn o" onClick={newChat}>+ New chat</button>
          </div>
          <nav aria-label="Saved chats">
            {chats.filter((chat) => chat.messages?.length).slice(0, 8).map((chat) => (
              <button type="button" key={chat.id} className="chip" onClick={() => setCurrent(chat.id)}>
                {chat.title}
              </button>
            ))}
          </nav>
          <section role="region" aria-label="Today">
            <div id="chat-messages" aria-label="Chat messages" aria-live="polite">
              {log.map((message, index) => {
                if (message.me) return <article key={index}><b>You: {message.me}</b></article>;
                if (message.err) return <p key={index} className="err">{message.err}</p>;
                return (
                  <article
                    key={index}
                    tabIndex={0}
                    onMouseEnter={() => {
                      clearTimeout(speakTimer.current);
                      speakTimer.current = setTimeout(() => speak(message.ai, me.prefs?.language), 700);
                    }}
                    onMouseLeave={() => clearTimeout(speakTimer.current)}
                    onFocus={() => speak(message.ai, me.prefs?.language)}
                  >
                    <Markdown source={message.ai} />
                    {message.tools?.length > 0 && <span className="note"> (INUA used: {message.tools.join(', ')})</span>}
                    {message.next && (
                      <button
                        type="button"
                        className="btn o"
                        onClick={() => navigate(
                          message.next.type === 'learn'
                            ? '/app/learn'
                            : message.next.type === 'add_skills'
                              ? '/app/profile'
                              : `/app/${message.next.type === 'business'
                                ? 'grow'
                                : message.next.type === 'prepare_cv'
                                  ? 'cv'
                                  : message.next.type}`,
                        )}
                      >
                        Go
                      </button>
                    )}
                    <button
                      type="button"
                      className="chip"
                      onClick={() => speak(message.ai, me.prefs?.language)}
                      aria-label="Read aloud"
                    >
                      🔊
                    </button>
                  </article>
                );
              })}
              {busy && <p role="status">Thinking…</p>}
            </div>
          </section>
          <div className="row">
            {['What next?', 'Simplify', 'Explain in Kiswahili', 'I need a remote job'].map((prompt) => (
              <button type="button" key={prompt} className="chip" onClick={() => ask(prompt)} disabled={busy}>
                {prompt}
              </button>
            ))}
          </div>
          <label htmlFor="up">Upload a job poster (PNG, JPEG, WebP, up to 4 MB)</label>
          <input id="up" type="file" accept="image/png,image/jpeg,image/webp" onChange={upload} />
          <p role="status">{imageStatus || storageError}</p>
          <label htmlFor="ci" className="sr">Message</label>
          <textarea id="ci" rows={2} value={text} onChange={(event) => setText(event.target.value)} />
          <div className="row" style={{ marginTop: 6 }}>
            <button type="button" className="btn o" aria-label="Speak" onClick={() => mic(setText, me.prefs?.language)}>🎤</button>
            <button type="button" className="btn" onClick={() => ask(text)} disabled={busy || !text.trim()}>Send</button>
          </div>
        </section>
      )}
    </>
  );
}

export default Companion;
