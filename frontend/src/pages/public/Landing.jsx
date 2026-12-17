import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useMe } from '../../context/AuthContext.jsx';
import Picture from '../../components/Picture.jsx';
import { IMAGES } from '../../images.js';

const EXAMPLES = ['I need a remote job', 'I want to learn digital marketing', 'Help me start a business'];

const MODES = [
  ['🔊', 'Listening mode', 'Answers and lessons are read aloud, in short steps.'],
  ['📖', 'Easy reading mode', 'Simple words, bigger text and fewer things on the screen.'],
  ['👆', 'Fewer taps mode', 'Speak instead of typing. Say “open jobs” or “read this page”.'],
  ['🌍', 'Your language', 'Ask for Kiswahili or English. AI replies follow your choice when the AI service is on.'],
];

const OUTCOMES = [
  ['learn', 'Learn', 'Short lessons and deeper modules with exercises, exams and certificates that anyone can verify online.'],
  ['work', 'Work', 'Jobs ranked by your skills, the gap explained, a CV built only from what you tell INUA, interview practice, and an application you confirm yourself.'],
  ['grow', 'Grow', 'Answer six simple questions and get a business plan with a 30-day action list.'],
];

const STEPS = [
  ['Tell INUA your goal', 'Type it or say it: “I need a remote job.”'],
  ['INUA adapts to you', 'It uses the way you like to communicate, never a diagnosis.'],
  ['Learn and prepare', 'Close the skill gap, build a truthful CV, practise the interview.'],
  ['You decide', 'Review everything. Nothing is sent until you confirm.'],
];

const PROMISES = [
  'Your CV is built only from what you tell INUA. Missing information is flagged, never invented.',
  'No application is sent without your confirmation.',
  'Employers see your skills and match. They never see your accessibility settings.',
  'You can delete your account and your data at any time.',
];

export default function Landing() {
  const { me } = useMe();
  const navigate = useNavigate();
  const [goal, setGoal] = useState('');

  function start(event) {
    event.preventDefault();
    try { if (goal.trim()) sessionStorage.setItem('inua_goal', goal.trim()); } catch { /* storage unavailable: the goal is simply not carried over */ }
    navigate(me ? '/app' : '/register');
  }

  return (
    <main id="main" tabIndex={-1} className="landing">
      <section className="hero">
        <div className="container hero-grid">
          <div>
            <p className="eyebrow">An AI companion for persons with disabilities</p>
            <h1>Learn. Work. Grow.<br /><span className="accent">On your terms.</span></h1>
            <p className="lead">Tell INUA what you want to achieve. It adapts to how you like to communicate, then guides you from learning a skill to finding work or starting a business.</p>
            <form className="hero-form" onSubmit={start}>
              <label htmlFor="hero-goal">What do you want to achieve?</label>
              <div className="hero-input">
                <input id="hero-goal" value={goal} onChange={(e) => setGoal(e.target.value)} placeholder="For example: I need a remote job" />
                <button className="btn">{me ? 'Continue' : 'Start free'}</button>
              </div>
              <div className="row" role="group" aria-label="Examples">
                {EXAMPLES.map((e) => <button type="button" key={e} className="chip" onClick={() => setGoal(e)}>{e}</button>)}
              </div>
            </form>
            <p className="note">Free to use. INUA never asks for your disability.{!me && <> Already have an account? <Link to="/login">Sign in</Link></>}</p>
          </div>
          <figure className="phone" aria-label="Example of an INUA conversation">
            <div className="bubble user">I need a remote job.</div>
            <div className="bubble ai"><b>Best match: Remote Customer Support Agent</b><br />You have 3 of 4 skills. Gap: CRM tools.<br />Next step: the Computer Basics course.</div>
            <div className="row"><span className="tag">🔊 Read aloud</span><span className="tag">Simplify</span><span className="tag">Kiswahili</span></div>
            <figcaption className="note">Example of how INUA responds.</figcaption>
          </figure>
        </div>
      </section>

      <section className="section" aria-labelledby="modes-h">
        <div className="container">
          <div className="split">
            <div>
              <h2 id="modes-h">Works the way you do</h2>
              <p className="section-lead">Choose a mode with one tap, then fine-tune. Your choices change the whole app and the AI.</p>
            </div>
            <Picture slot="adapt" />
          </div>
          <div className="grid">
            {MODES.map(([icon, title, text]) => (
              <article className="card feature" key={title}><p className="icon" aria-hidden="true">{icon}</p><h3>{title}</h3><p>{text}</p></article>
            ))}
          </div>
        </div>
      </section>

      {IMAGES.community.enabled && (
        <section className="section" aria-label="Our community">
          <div className="container"><figure className="community"><Picture slot="community" />{IMAGES.community.caption && <figcaption className="note">{IMAGES.community.caption}</figcaption>}</figure></div>
        </section>
      )}

      <section className="section band" aria-labelledby="outcomes-h">
        <div className="container">
          <h2 id="outcomes-h">One companion, three ways forward</h2>
          <div className="grid">
            {OUTCOMES.map(([slot, title, text]) => (
              <article className="card feature" key={title}><Picture slot={slot} /><h3>{title}</h3><p>{text}</p></article>
            ))}
          </div>
        </div>
      </section>

      <section className="section" aria-labelledby="how-h">
        <div className="container">
          <h2 id="how-h">How it works</h2>
          <ol className="steps">
            {STEPS.map(([title, text], i) => (
              <li key={title}><span className="step-no" aria-hidden="true">{i + 1}</span><div><h3>{title}</h3><p>{text}</p></div></li>
            ))}
          </ol>
        </div>
      </section>

      <section className="section band" aria-labelledby="trust-h">
        <div className="container trust">
          <div>
            <h2 id="trust-h">You stay in control</h2>
            <p className="section-lead">AI does the heavy reading, searching and drafting. You make the decisions.</p>
          </div>
          <ul className="ticks">{PROMISES.map((p) => <li key={p}>{p}</li>)}</ul>
          <p className="note trust-note">We are honest about limits: INUA does not translate sign language yet. Text, read-aloud, simple language and voice commands are available today.</p>
        </div>
      </section>

      <section className="section" aria-labelledby="emp-h">
        <div className="container employer-band">
          <Picture slot="employers" className="employer-pic" />
          <div>
            <h2 id="emp-h">Hiring? Find skilled people.</h2>
            <p>Post a job in minutes. See candidates by skills and skill match, and shortlist with a clear reason for every decision.</p>
          </div>
          <Link className="btn" to="/register?role=employer">Post a job</Link>
        </div>
      </section>

      <section className="section cta" aria-labelledby="cta-h">
        <div className="container">
          <h2 id="cta-h">Ready when you are</h2>
          <p className="section-lead">Tell INUA what you want to achieve and take the first step today.</p>
          <div className="row center">
            <Link className="btn" to={me ? '/app' : '/register'}>{me ? 'Open INUA' : 'Get started free'}</Link>
            <Link className="btn o" to="/how-it-works">See how it works</Link>
          </div>
        </div>
      </section>
    </main>
  );
}
