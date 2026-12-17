import React from 'react';
import { Link, useParams } from 'react-router-dom';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';

/** A full course: modules with their topics and exam. Modules still being written say so plainly. */
export default function Course() {
  const { cid } = useParams();
  const [course, retry] = useLoad('/api/curriculum/courses/' + cid);
  return (
    <State s={course} retry={retry}>
      {(c) => {
        const written = c.modules.filter((m) => m.available).length;
        const passed = c.modules.filter((m) => m.passed).length;
        return (
          <>
            <Link className="backlink" to="/app/learn">← All courses</Link>
            <h1>{c.title}</h1>
            <div className="card">
              <p><b>{c.modules.length} modules</b> · {written} ready to study · {passed} passed</p>
              <p className="note">Study the topics in order, do each exercise, then take the module exam (pass mark is shown on each module). Finishing every module adds {c.grants.join(', ')} to your profile. {written < c.modules.length && 'More modules are being written; their planned topics are listed so you can see where the course is going.'}</p>
              {passed > 0 && (
                <p>Your certificates: {c.modules.filter((m) => m.passed).map((m) => <Link key={m.id} className="chip" to={`/app/learn/certificate/${m.id}`}>Module {m.position}</Link>)}</p>
              )}
              <div className="bar" role="progressbar" aria-valuenow={passed} aria-valuemin="0" aria-valuemax={c.modules.length} aria-label="Modules passed"><i style={{ width: (100 * passed) / c.modules.length + '%' }} /></div>
            </div>
            {c.modules.map((m) => (
              <details className="card" key={m.id} open={m.available && !m.passed && m.topics_done < m.topic_count && m.position <= 2}>
                <summary><b>Module {m.position}: {m.title}</b>&nbsp;
                  {m.passed ? <span className="tag ok">passed {m.best_score}%</span> : m.available ? <span className="tag">{m.topics_done}/{m.topic_count} topics</span> : <span className="tag">notes being written</span>}
                </summary>
                <p>{m.summary}</p>
                {m.available ? (
                  <>
                    <ol>{m.topics.map((t) => <li key={t.id}><Link to={`/app/learn/topic/${t.id}`}>{t.title}</Link>{t.done && ' ✓'}</li>)}</ol>
                    <p><Link className={m.topics_done === m.topic_count ? 'btn' : 'btn o'} to={`/app/learn/exam/${m.id}`}>Module exam ({m.exam_questions} questions, pass mark {m.pass_mark}%)</Link></p>
                    {m.passed && <p><Link className="btn o" to={`/app/learn/certificate/${m.id}`}>View certificate</Link></p>}
                    {m.topics_done < m.topic_count && <p className="note">The exam opens when every topic is complete.</p>}
                  </>
                ) : (
                  <>
                    <p className="note">Planned topics (notes, exercises and the exam are still being written):</p>
                    <ol>{m.topics.map((t) => <li key={t.id}>{t.title}</li>)}</ol>
                  </>
                )}
              </details>
            ))}
          </>
        );
      }}
    </State>
  );
}
