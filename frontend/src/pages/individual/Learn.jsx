import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../../api/client.js';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';

export default function Learn() {
  const [courses, retry] = useLoad('/api/learning/courses');
  const [goal, setGoal] = useState('');
  const [plan, setPlan] = useState(null);
  const [error, setError] = useState('');

  async function makePlan(event) {
    event.preventDefault();
    setError('');
    try {
      setPlan(await api('/api/learning/plan?goal=' + encodeURIComponent(goal)));
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <>
      <h1>Learn digital skills</h1>
      <form className="card" onSubmit={makePlan}>
        <label htmlFor="g">What do you want to learn?</label>
        <input id="g" value={goal} onChange={(e) => setGoal(e.target.value)} placeholder="I know nothing about digital marketing" />
        <p><button className="btn" disabled={!goal.trim()}>Make my learning path</button></p>
        <div aria-live="polite">
          {error && <p className="err">{error}</p>}
          {plan && !plan.matched && <p>{plan.message}</p>}
          {plan?.matched && (
            <>
              <h2>{plan.course.title}</h2>
              <p>Level: <b>{plan.level}</b> <span className="note">(from {plan.level_source})</span></p>
              <ol>{plan.steps.map((s) => <li key={plan.curriculum ? s.module_id : s.lesson_id}>{s.done ? '✓ ' : ''}{s.title}</li>)}</ol>
              {plan.curriculum ? (
                <Link className="btn" to={`/app/learn/course/${plan.course.id}`}>Open course and continue</Link>
              ) : plan.next_lesson_id ? (
                <Link className="btn" to={`/app/learn/${plan.course.id}/${plan.next_lesson_id}`}>Start next lesson</Link>
              ) : (
                <p className="ok">Course complete. Skills added: {plan.grants.join(', ')}.</p>
              )}
            </>
          )}
        </div>
      </form>
      <h2>All courses</h2>
      <State s={courses} retry={retry}>
        {(d) => d.courses.map((c) => (
          <div className="card" key={c.id}>
            <h3>{c.title}</h3>
            <p><Link className="btn" to={`/app/learn/course/${c.id}`}>Full course: 12 modules, notes and exams</Link></p>
            <p>Builds: {c.grants.join(', ')} · {c.lessons.length
              ? `${c.lessons.filter((l) => l.done).length}/${c.lessons.length} lessons done`
              : `${c.available_modules} of ${c.modules} modules ready`}</p>
            <div className="row">{c.lessons.map((l) => <Link key={l.id} className={'btn' + (l.done ? ' o' : '')} to={`/app/learn/${c.id}/${l.id}`}>{l.done ? '✓ ' : ''}{l.title}</Link>)}</div>
          </div>
        ))}
      </State>
    </>
  );
}
