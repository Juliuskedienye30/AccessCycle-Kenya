import React, { useState } from 'react';
import { api } from '../../api/client.js';
import { useMe } from '../../context/AuthContext.jsx';
import useLoad from '../../hooks/useLoad.js';
import { mic } from '../../hooks/useSpeech.js';
import State from '../../components/State.jsx';
import Markdown from '../../components/Markdown.jsx';

export default function Interview() {
  const { me } = useMe();
  const [jobs] = useLoad('/api/jobs');
  const [jobId, setJobId] = useState('');
  const [questions, retry] = useLoad('/api/career/interview/questions' + (jobId ? '?job_id=' + jobId : ''), [jobId]);
  const [index, setIndex] = useState(0);
  const [answer, setAnswer] = useState('');
  const [feedback, setFeedback] = useState(null);
  const [error, setError] = useState('');

  async function evaluate() {
    setError('');
    try {
      setFeedback(await api('/api/career/interview/evaluate', { method: 'POST', body: { answer } }));
    } catch (e) {
      setError(e.message);
    }
  }

  function next(total) {
    setIndex((index + 1) % total);
    setAnswer('');
    setFeedback(null);
  }

  return (
    <>
      <h1>Interview practice</h1>
      <div className="card">
        <label htmlFor="job">Practise for a specific job (optional)</label>
        <select id="job" value={jobId} onChange={(e) => { setJobId(e.target.value); setIndex(0); setFeedback(null); }}>
          <option value="">General questions</option>
          {jobs.data?.jobs.map((j) => <option key={j.id} value={j.id}>{j.title}</option>)}
        </select>
      </div>
      <State s={questions} retry={retry}>
        {(d) => (
          <div className="card">
            <p className="note">Question {index + 1} of {d.questions.length}{d.job ? ` · ${d.job}` : ''}</p>
            <h2>{d.questions[index]}</h2>
            <label htmlFor="ans" className="sr">Your answer</label>
            <textarea id="ans" rows={5} value={answer} onChange={(e) => setAnswer(e.target.value)} />
            <div className="row" style={{ marginTop: 8 }}>
              <button className="btn o" onClick={() => mic(setAnswer, me.prefs?.language)}>🎤 Speak</button>
              <button className="btn" onClick={evaluate}>Get feedback</button>
              <button className="btn o" onClick={() => next(d.questions.length)}>Next question</button>
            </div>
            <div aria-live="polite">
              {error && <p className="err">{error}</p>}
              {feedback && (
                <>
                  {Object.entries(feedback.scores).map(([k, v]) => (
                    <div key={k}><p>{k}: <b>{v}/10</b></p><div className="bar" aria-hidden="true"><i style={{ width: v * 10 + '%' }} /></div></div>
                  ))}
                  <p><b>Improve:</b></p>
                  <Markdown source={feedback.improve} />
                  {feedback.ai_feedback && <><p><b>INUA AI:</b></p><Markdown source={feedback.ai_feedback} /></>}
                  <p className="note">Scores method: {feedback.method}. Try the same question again after improving your answer.</p>
                </>
              )}
            </div>
          </div>
        )}
      </State>
    </>
  );
}
