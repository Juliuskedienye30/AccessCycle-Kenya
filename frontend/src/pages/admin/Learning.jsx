import React, { useState } from 'react';
import { api } from '../../api/client.js';
import useLoad from '../../hooks/useLoad.js';
import State from '../../components/State.jsx';

const BLANK = { title: '', body: '', simple: '', question: '', options: '', answer: '1', explain: '' };

/** Add, edit and delete lessons. Options: one per line; "correct option" is its position (1 = first line). */
export default function Learning() {
  const [courses, retry] = useLoad('/api/admin/learning');
  const [form, setForm] = useState(BLANK);
  const [target, setTarget] = useState(null);    // { courseId } to add, { lessonId } to edit
  const [message, setMessage] = useState('');
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  function edit(lesson) {
    setTarget({ lessonId: lesson.id });
    setForm({ ...lesson, options: lesson.options.join('\n'), answer: String(lesson.answer + 1) });
  }

  async function submit(event) {
    event.preventDefault();
    const body = { title: form.title, body: form.body, simple: form.simple, question: form.question, explain: form.explain, options: form.options.split('\n').map((o) => o.trim()).filter(Boolean), answer: Number(form.answer) - 1 };
    try {
      if (target.lessonId) await api('/api/admin/lessons/' + target.lessonId, { method: 'PUT', body });
      else await api(`/api/admin/courses/${target.courseId}/lessons`, { method: 'POST', body });
      setMessage('Saved.');
      setTarget(null);
      setForm(BLANK);
      retry();
    } catch (e) {
      setMessage(e.message);
    }
  }

  async function remove(lesson) {
    if (!window.confirm(`Delete "${lesson.title}"? Learners' progress on it is removed.`)) return;
    await api('/api/admin/lessons/' + lesson.id, { method: 'DELETE' });
    retry();
  }

  return (
    <>
      <h1>Learning content</h1>
      <p role="status">{message}</p>
      {target && (
        <form className="card" onSubmit={submit}>
          <h2>{target.lessonId ? 'Edit lesson' : 'New lesson'}</h2>
          <label htmlFor="lt">Title</label><input id="lt" required value={form.title} onChange={set('title')} />
          <label htmlFor="lb">Lesson text</label><textarea id="lb" required rows={4} value={form.body} onChange={set('body')} />
          <label htmlFor="ls">Simple-language version</label><textarea id="ls" rows={2} value={form.simple} onChange={set('simple')} />
          <label htmlFor="lq">Question</label><input id="lq" required value={form.question} onChange={set('question')} />
          <label htmlFor="lo">Answer options (one per line, 2 to 5)</label><textarea id="lo" required rows={3} value={form.options} onChange={set('options')} />
          <label htmlFor="la">Correct option number</label><input id="la" type="number" min="1" max="5" value={form.answer} onChange={set('answer')} />
          <label htmlFor="le">Explanation shown after answering</label><input id="le" value={form.explain} onChange={set('explain')} />
          <div className="row" style={{ marginTop: 8 }}><button className="btn">Save lesson</button><button type="button" className="btn o" onClick={() => { setTarget(null); setForm(BLANK); }}>Cancel</button></div>
        </form>
      )}
      <State s={courses} retry={retry}>
        {(d) => d.courses.map((c) => (
          <section className="card" key={c.id}>
            <h2>{c.title}</h2>
            {c.lessons.map((l) => (
              <p key={l.id}>{l.title} <button className="chip" onClick={() => edit(l)}>Edit</button> <button className="chip" onClick={() => remove(l)}>Delete</button></p>
            ))}
            <button className="btn o" onClick={() => { setTarget({ courseId: c.id }); setForm(BLANK); }}>Add a lesson</button>
          </section>
        ))}
      </State>
    </>
  );
}
