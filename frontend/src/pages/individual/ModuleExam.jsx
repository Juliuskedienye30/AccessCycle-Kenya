import React, { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { api } from '../../api/client.js';
import { useMe } from '../../context/AuthContext.jsx';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';

export default function ModuleExam() {
  const { mid } = useParams();
  const { reload } = useMe();
  const [exam, retry] = useLoad(`/api/curriculum/modules/${mid}/exam`);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  async function submit(questions) {
    setError('');
    try {
      const r = await api(`/api/curriculum/modules/${mid}/exam`, { method: 'POST', body: { answers: questions.map((_, i) => answers[i]) } });
      setResult(r);
      if (r.course_complete) reload();
    } catch (e) { setError(e.message); }
  }

  return (
    <State s={exam} retry={retry}>
      {(e) => (
        <>
          <h1>{e.module}: exam</h1>
          <p>{e.questions.length} questions · pass mark {e.pass_mark}%{e.best_score !== null && ` · your best score ${e.best_score}%`}</p>
          {result ? (
            <div className="card" aria-live="polite">
              <h2 className={result.passed ? 'ok' : 'err'}>{result.passed ? 'Passed' : 'Not passed yet'}: {result.score}%</h2>
              {result.course_complete && <p className="ok">Course complete. Skills added to your profile: {result.skills_added.join(', ') || 'already on your profile'}.</p>}
              {!result.passed && <p>Read the explanations, revise the notes and try again. You need {result.pass_mark}% to pass.</p>}
              <ol>
                {e.questions.map((q, i) => (
                  <li key={i}>
                    <b>{q.q}</b><br />
                    {result.results[i].correct ? <span className="ok">Correct.</span> : <span className="err">Not correct. The answer is: {q.options[result.results[i].correct_option]}.</span>} {result.results[i].explain}
                  </li>
                ))}
              </ol>
              <div className="row">
                <button className="btn" onClick={() => { setResult(null); setAnswers({}); }}>Try again</button>
                <Link className="btn o" to={`/app/learn`}>Back to Learn</Link>
                {result.passed && <Link className="btn o" to={`/app/learn/certificate/${mid}`}>View certificate</Link>}
              </div>
            </div>
          ) : (
            <form className="card" onSubmit={(ev) => { ev.preventDefault(); submit(e.questions); }}>
              {e.questions.map((q, i) => (
                <fieldset key={i} style={{ border: 0, padding: 0, margin: '0 0 16px' }}>
                  <legend><b>{i + 1}. {q.q}</b></legend>
                  {q.options.map((o, j) => (
                    <label key={j} style={{ fontWeight: 400 }}><input type="radio" style={{ width: 'auto' }} name={`e${i}`} checked={answers[i] === j} onChange={() => setAnswers({ ...answers, [i]: j })} /> {o}</label>
                  ))}
                </fieldset>
              ))}
              {error && <p className="err" role="alert">{error}</p>}
              <button className="btn" disabled={Object.keys(answers).length < e.questions.length}>Submit exam</button>
              <p className="note">Answer every question to submit. Your answers are marked by the server.</p>
            </form>
          )}
        </>
      )}
    </State>
  );
}
