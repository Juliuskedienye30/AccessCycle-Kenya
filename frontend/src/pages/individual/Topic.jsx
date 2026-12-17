import React, { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { api } from '../../api/client.js';
import { useMe } from '../../context/AuthContext.jsx';
import useLoad from '../../hooks/useLoad.js';
import { speak } from '../../hooks/useSpeech.js';
import State from '../../components/State.jsx';
import Markdown from '../../components/Markdown.jsx';
import Assist from '../../components/Assist.jsx';

function Choice({ tid, index, ex, done, onDone }) {
  const [pick, setPick] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  async function check() {
    setError('');
    try {
      const r = await api(`/api/curriculum/topics/${tid}/check`, { method: 'POST', body: { index, answer: pick } });
      setResult(r);
      if (r.correct) onDone();
    } catch (e) { setError(e.message); }
  }
  return (
    <fieldset className="card">
      <legend><b>{ex.q}</b></legend>
      {ex.options.map((o, i) => (
        <label key={i} style={{ fontWeight: 400 }}><input type="radio" style={{ width: 'auto' }} name={`q${index}`} checked={pick === i} onChange={() => { setPick(i); setResult(null); }} /> {o}</label>
      ))}
      <p><button className="btn o" onClick={check} disabled={pick === null}>Check answer</button> {done && <span className="ok">✓ done</span>}</p>
      <div aria-live="polite">{error && <span className="err">{error}</span>}{result && <span className={result.correct ? 'ok' : 'err'}>{result.correct ? 'Correct. ' : 'Not quite. Try again. '}{result.correct && result.explain}</span>}</div>
    </fieldset>
  );
}

function Practice({ tid, index, ex, onDone }) {
  const [text, setText] = useState('');
  const [model, setModel] = useState('');
  const [error, setError] = useState('');
  async function show() {
    setError('');
    try {
      const r = await api(`/api/curriculum/topics/${tid}/practice`, { method: 'POST', body: { index, response: text } });
      setModel(r.model_answer);
      onDone();
    } catch (e) { setError(e.message); }
  }
  return (
    <div className="card">
      <label htmlFor={`p${index}`}><b>Practice:</b> {ex.task}</label>
      <textarea id={`p${index}`} rows={4} value={text} onChange={(e) => setText(e.target.value)} />
      <p><button className="btn o" onClick={show}>Show model answer</button></p>
      <div aria-live="polite">{error && <p className="err">{error}</p>}{model && <p><b>Model answer:</b> {model}</p>}</div>
    </div>
  );
}

/** Keyed by topic id so every topic starts with fresh exercise and completion state. */
export default function Topic() {
  const { tid } = useParams();
  return <TopicView key={tid} tid={tid} />;
}

function TopicView({ tid }) {
  const { me } = useMe();
  const [data, retry] = useLoad('/api/curriculum/topics/' + tid, [tid]);
  const [checks, setChecks] = useState({});
  const [message, setMessage] = useState('');
  const [completed, setCompleted] = useState(false);

  async function complete() {
    setMessage('');
    try {
      const r = await api(`/api/curriculum/topics/${tid}/complete`, { method: 'POST' });
      setCompleted(true);
      setMessage(`Topic complete. ${r.topics_done} of ${r.topic_count} topics done in this module.`);
    } catch (e) { setMessage(e.message); }
  }

  return (
    <State s={data} retry={retry}>
      {(t) => (
        <>
          <Link className="backlink" to={`/app/learn/course/${t.course_id}`}>← Module {t.module.position}: {t.module.title}</Link>
          <h1>{t.title}</h1>
          <div className="card">
            <Markdown source={t.notes} />
            <button className="btn o" onClick={() => speak(t.notes.replace(/[#*`]/g, ''), me.prefs?.language)}>🔊 Read to me</button>
          </div>
          <Assist text={t.notes.replace(/[#*`]/g, '')} />
          <h2>Exercises</h2>
          {t.exercises.map((ex, i) => ex.type === 'choice'
            ? <Choice key={i} tid={t.id} index={i} ex={ex} done={!!(t.checks[i] || checks[i])} onDone={() => setChecks({ ...checks, [i]: true })} />
            : <Practice key={i} tid={t.id} index={i} ex={ex} onDone={() => setChecks({ ...checks, [i]: true })} />)}
          <div className="card">
            <button className="btn" onClick={complete}>{t.completed || completed ? '✓ Completed. Save again' : 'Mark topic complete'}</button>
            <p role="status">{message}</p>
            <div className="row">
              {t.prev_id && <Link className="btn o" to={`/app/learn/topic/${t.prev_id}`}>← Previous topic</Link>}
              {t.next_id ? <Link className="btn o" to={`/app/learn/topic/${t.next_id}`}>Next topic →</Link> : <Link className="btn o" to={`/app/learn/exam/${t.module.id}`}>Go to the module exam</Link>}
            </div>
          </div>
        </>
      )}
    </State>
  );
}
