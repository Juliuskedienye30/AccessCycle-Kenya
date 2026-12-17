import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { api } from '../../api/client.js';
import { useMe } from '../../context/AuthContext.jsx';
import useLoad from '../../hooks/useLoad.js';
import { mic, speak } from '../../hooks/useSpeech.js';

const ROUTES = { learn: '/app/learn', work: '/app/work', cv: '/app/cv', interview: '/app/interview', business: '/app/grow', add_skills: '/app/profile', prepare_cv: '/app/cv' };

/** Goal-first home: one question, three outcomes, and where you stopped. */
export default function Home() {
  const { me } = useMe();
  const navigate = useNavigate();
  const [text, setText] = useState(() => {
    try {                                    // a goal typed on the landing page is carried over once
      const goal = sessionStorage.getItem('inua_goal');
      sessionStorage.removeItem('inua_goal');
      return goal || '';
    } catch { return ''; }
  });
  const [reply, setReply] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [courses] = useLoad('/api/learning/courses');

  async function send() {
    setError('');
    setReply(null);
    setBusy(true);
    try {
      const r = await api('/api/ai/chat', { method: 'POST', body: { message: text } });
      setReply(r);
      if (me.prefs?.output_mode === 'audio') speak(r.message, me.prefs?.language);
    } catch (e) {
      setError(e.message);
    }
    setBusy(false);
  }

  function goNext(next) {
    navigate(next?.job_id ? `/app/work/${next.job_id}` : ROUTES[next?.type] || '/app/work');
  }

  const started = courses.data?.courses.find((c) => c.lessons.some((l) => l.done) && c.lessons.some((l) => !l.done));
  const nextLesson = started?.lessons.find((l) => !l.done);

  return (
    <>
      <h1>What would you like to accomplish?</h1>
      <div className="card">
        <label htmlFor="goal">Tell INUA what you need</label>
        <textarea id="goal" rows={3} value={text} onChange={(e) => setText(e.target.value)} placeholder="I need a remote job." />
        <div className="row" style={{ marginTop: 8 }}>
          <button className="btn o" onClick={() => mic(setText, me.prefs?.language)}>🎤 Speak</button>
          <button className="btn" onClick={send} disabled={!text.trim() || busy}>{busy ? 'Thinking…' : 'Send'}</button>
        </div>
        <div aria-live="polite">
          {error && <p className="err" role="alert">{error}</p>}
          {reply && (
            <>
              <p style={{ whiteSpace: 'pre-wrap' }}>{reply.message}</p>
              {reply.tools_used?.length > 0 && <p className="note">INUA used: {reply.tools_used.join(', ')}</p>}
              {reply.next && <button className="btn" onClick={() => goNext(reply.next)}>Do this next</button>}
            </>
          )}
        </div>
      </div>
      <div className="tri">
        <Link to="/app/learn"><b>Learn</b><br />Build digital skills</Link>
        <Link to="/app/work"><b>Work</b><br />Find and prepare for jobs</Link>
        <Link to="/app/grow"><b>Grow</b><br />Plan a business</Link>
      </div>
      <section className="card" aria-labelledby="cont-h">
        <h2 id="cont-h">Continue where you stopped</h2>
        {nextLesson ? (
          <p><Link className="btn" to={`/app/learn/${started.id}/${nextLesson.id}`}>{started.title}: {nextLesson.title}</Link></p>
        ) : (
          <p>Nothing in progress yet. <Link to="/app/learn">Start a lesson</Link>.</p>
        )}
        <h2>Recommended next step</h2>
        {me.skills.length === 0 ? <p><Link className="btn o" to="/app/profile">Add your skills</Link> so INUA can match jobs to you.</p> : <p><Link className="btn o" to="/app/work">See jobs that match your skills</Link></p>}
      </section>
    </>
  );
}
