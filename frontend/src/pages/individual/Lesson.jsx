import React, { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { api } from '../../api/client.js';
import { useMe } from '../../context/AuthContext.jsx';
import useLoad from '../../hooks/useLoad.js';
import { speak } from '../../hooks/useSpeech.js';
import State from '../../components/State.jsx';
import Assist from '../../components/Assist.jsx';

export default function Lesson() {
  const { lid } = useParams();
  const { me, reload } = useMe();
  const [lesson, retry] = useLoad('/api/learning/lessons/' + lid, [me.prefs?.simple_language, lid]);
  const [choice, setChoice] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  async function check() {
    setError('');
    try {
      const r = await api(`/api/learning/lessons/${lid}/answer`, { method: 'POST', body: { answer: choice } });
      setResult(r);
      if (r.correct) reload();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <State s={lesson} retry={retry}>
      {(d) => (
        <>
          <Link className="backlink" to="/app/learn">← Courses</Link>
          <h1>{d.title}</h1>
          <div className="card">
            <p>{d.body}</p>
            <button className="btn o" onClick={() => speak(d.body, me.prefs?.language)}>🔊 Read to me</button>
          </div>
          <Assist text={d.body} />
          <fieldset className="card">
            <legend><b>{d.question}</b></legend>
            {d.options.map((o, i) => (
              <label key={i} style={{ fontWeight: 400 }}>
                <input type="radio" style={{ width: 'auto' }} name="q" checked={choice === i} onChange={() => { setChoice(i); setResult(null); }} /> {o}
              </label>
            ))}
            <p><button className="btn" onClick={check} disabled={choice === null}>Check answer</button></p>
            <div aria-live="polite">
              {error && <p className="err">{error}</p>}
              {result && <p className={result.correct ? 'ok' : 'err'}>{result.correct ? 'Correct. ' : 'Not quite. '}{result.explain} {result.next}</p>}
              {result?.course_complete && <p className="ok">Course complete. Skills added to your profile: {result.skills_added.join(', ') || 'none new'}.</p>}
              {result?.correct && result.next_lesson_id && <Link className="btn" to={`/app/learn/${d.course_id}/${result.next_lesson_id}`}>Next lesson</Link>}
              {result?.correct && !result.next_lesson_id && <Link className="btn" to="/app/work">Find jobs for my new skills</Link>}
            </div>
          </fieldset>
        </>
      )}
    </State>
  );
}
