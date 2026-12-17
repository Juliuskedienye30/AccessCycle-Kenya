import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight, BriefcaseBusiness, Check, ChevronRight, FileText, Mail,
  MessageCircle, Pencil, Search, Sparkles, UserRound,
} from 'lucide-react';
import { api } from '../../api/client.js';
import { SK } from '../../constants.js';
import { useMe } from '../../context/AuthContext.jsx';
import PreferencesForm from '../../components/PreferencesForm.jsx';
import AccountSecurity from '../../components/AccountSecurity.jsx';

const SKILL_CATEGORIES = {
  Communication: ['Communication', 'Customer service'],
  'Technology & IT': ['Computer basics', 'CRM tools', 'Data entry'],
  'Creative & Content': ['Social media', 'Content writing', 'Graphic design'],
  Business: ['Online selling'],
  Freelancing: ['Freelancing'],
};

function initials(name) {
  const parts = (name || '').trim().split(/\s+/).filter(Boolean);
  return parts.length ? parts.slice(0, 2).map((part) => part[0].toUpperCase()).join('') : 'IN';
}

function accountType(role) {
  return ({ individual: 'Individual user', employer: 'Employer', admin: 'Administrator' })[role] || 'INUA account';
}

function completionFor(me) {
  const prefs = me.prefs || {};
  const checks = [
    Boolean(me.name?.trim()),
    Boolean(me.email),
    (me.skills || []).length > 0,
    Boolean(prefs.onboarded),
    Boolean(prefs.language || prefs.output_mode || prefs.simple_language || prefs.high_contrast),
  ];
  const complete = checks.filter(Boolean).length;
  return { percent: Math.round((complete / checks.length) * 100), complete, total: checks.length };
}

export default function Profile() {
  const { me, reload } = useMe();
  const [editing, setEditing] = useState(false);
  const [name, setName] = useState(me.name || '');
  const [profileStatus, setProfileStatus] = useState('');
  const [profileError, setProfileError] = useState('');
  const [savingProfile, setSavingProfile] = useState(false);
  const nameInput = useRef(null);
  const completion = completionFor(me);

  useEffect(() => {
    if (editing) {
      nameInput.current?.focus();
      document.getElementById('profile-personal-info')?.scrollIntoView?.({ behavior: 'smooth', block: 'center' });
    }
  }, [editing]);

  useEffect(() => {
    setName(me.name || '');
  }, [me.name]);

  async function saveName(event) {
    event.preventDefault();
    const cleanName = name.trim();
    if (!cleanName) {
      setProfileError('Enter your name to save your profile.');
      setProfileStatus('');
      return;
    }
    setSavingProfile(true);
    setProfileError('');
    setProfileStatus('');
    try {
      await api('/api/profile', { method: 'PUT', body: { name: cleanName } });
      await reload();
      setName(cleanName);
      setEditing(false);
      setProfileStatus('Profile information saved.');
    } catch (error) {
      setProfileError(error.message);
    } finally {
      setSavingProfile(false);
    }
  }

  function openCompanion() {
    window.dispatchEvent(new Event('inua:open-companion'));
  }

  return (
    <div className="profile-page">
      <header className="profile-heading">
        <div className="profile-heading-icon"><UserRound size={25} aria-hidden="true" /></div>
        <div>
          <p className="profile-eyebrow">INUA AI · Personal workspace</p>
          <h1>Profile &amp; Settings</h1>
          <p>Manage your profile, preferences and account settings.</p>
        </div>
      </header>

      <section className="profile-overview profile-card" aria-label="Profile overview">
        <div className="profile-identity">
          <div className="profile-avatar" aria-hidden="true">{initials(me.name)}</div>
          <div>
            <h2>{me.name || 'Your profile'}</h2>
            <span className="profile-role"><UserRound size={14} aria-hidden="true" />{accountType(me.role)}</span>
            <p className="profile-email">{me.email}</p>
          </div>
        </div>
        <div className="profile-completion">
          <div className="profile-completion-heading">
            <strong>Profile completeness</strong>
            <span>{completion.percent}%</span>
          </div>
          <div
            className="profile-progress"
            role="progressbar"
            aria-label="Profile completeness"
            aria-valuemin={0}
            aria-valuemax={100}
            aria-valuenow={completion.percent}
          >
            <span style={{ width: `${completion.percent}%` }} />
          </div>
          <p>{completion.complete} of {completion.total} profile details complete</p>
        </div>
        <button className="profile-primary-button" type="button" onClick={() => setEditing(true)}>
          <Pencil size={16} aria-hidden="true" /> Edit profile
        </button>
      </section>

      <div className="profile-dashboard">
        <div className="profile-main-column">
          <section className="profile-card profile-personal" id="profile-personal-info" aria-labelledby="personal-heading">
            <div className="profile-section-heading">
              <span className="profile-icon-tile"><UserRound size={19} aria-hidden="true" /></span>
              <div>
                <h2 id="personal-heading">Personal information</h2>
                <p>Keep your account details up to date.</p>
              </div>
              {!editing && (
                <button className="profile-quiet-button" type="button" onClick={() => setEditing(true)}>
                  <Pencil size={15} aria-hidden="true" /> Edit
                </button>
              )}
            </div>
            <form onSubmit={saveName}>
              <div className="profile-details">
                <div className="profile-detail-row">
                  <UserRound size={17} aria-hidden="true" />
                  {editing
                    ? <label className="profile-detail-label" htmlFor="profile-name">Full name</label>
                    : <span className="profile-detail-label">Full name</span>}
                  {editing ? (
                    <input
                      ref={nameInput}
                      id="profile-name"
                      autoComplete="name"
                      maxLength={120}
                      required
                      value={name}
                      onChange={(event) => setName(event.target.value)}
                    />
                  ) : <strong>{me.name || 'Add your name'}</strong>}
                </div>
                <div className="profile-detail-row">
                  <Mail size={17} aria-hidden="true" />
                  <span className="profile-detail-label">Email</span>
                  <strong>{me.email}</strong>
                </div>
                <div className="profile-detail-row">
                  <BriefcaseBusiness size={17} aria-hidden="true" />
                  <span className="profile-detail-label">Account type</span>
                  <strong>{accountType(me.role)}</strong>
                </div>
              </div>
              {editing && (
                <div className="profile-form-actions">
                  <button className="profile-primary-button" type="submit" disabled={savingProfile}>
                    <Check size={16} aria-hidden="true" /> {savingProfile ? 'Saving…' : 'Save changes'}
                  </button>
                  <button
                    className="profile-quiet-button"
                    type="button"
                    onClick={() => { setName(me.name || ''); setEditing(false); setProfileError(''); }}
                    disabled={savingProfile}
                  >
                    Cancel
                  </button>
                </div>
              )}
            </form>
            {profileError && <p className="profile-error" role="alert">{profileError}</p>}
            {profileStatus && <p className="profile-status" role="status">{profileStatus}</p>}
          </section>

          <PreferencesForm />

          <SkillsSection initialSkills={me.skills || []} />
        </div>

        <aside className="profile-side-column" aria-label="Career and account actions">
          <section className="profile-companion-card">
            <div className="profile-companion-art" aria-hidden="true"><MessageCircle size={42} /></div>
            <div>
              <p className="profile-eyebrow">Your AI companion</p>
              <h2>Support that works your way</h2>
              <p>Ask INUA for help with learning, work, or growing a business. Your preferences guide how it responds.</p>
              <button type="button" className="profile-companion-button" onClick={openCompanion}>
                Open INUA companion <ArrowRight size={16} aria-hidden="true" />
              </button>
            </div>
          </section>

          <section className="profile-card profile-link-card" aria-labelledby="career-heading">
            <div className="profile-section-heading">
              <span className="profile-icon-tile"><BriefcaseBusiness size={19} aria-hidden="true" /></span>
              <div>
                <h2 id="career-heading">CV &amp; Career</h2>
                <p>Manage your career tools.</p>
              </div>
            </div>
            <Link className="profile-action-link" to="/app/cv">
              <FileText size={18} aria-hidden="true" />
              <span><strong>My CV</strong><small>View or update your CV</small></span>
              <ChevronRight size={18} aria-hidden="true" />
            </Link>
            <Link className="profile-action-link" to="/app/interview">
              <MessageCircle size={18} aria-hidden="true" />
              <span><strong>Interview practice</strong><small>Prepare for your next opportunity</small></span>
              <ChevronRight size={18} aria-hidden="true" />
            </Link>
          </section>

          <AccountSecurity />
        </aside>
      </div>
    </div>
  );
}

function SkillsSection({ initialSkills }) {
  const { me, reload } = useMe();
  const [selected, setSelected] = useState(initialSkills);
  const [category, setCategory] = useState('All');
  const [query, setQuery] = useState('');
  const [saving, setSaving] = useState(false);
  const [status, setStatus] = useState('');
  const [error, setError] = useState('');
  const categories = ['All', ...Object.keys(SKILL_CATEGORIES)];
  const skills = useMemo(() => SK.filter((skill) => (
    (category === 'All' || SKILL_CATEGORIES[category].includes(skill))
    && skill.toLowerCase().includes(query.trim().toLowerCase())
  )), [category, query]);
  const savedSkills = me.skills || [];
  const hasChanges = selected.length !== savedSkills.length || selected.some((skill) => !savedSkills.includes(skill));

  useEffect(() => setSelected(initialSkills), [initialSkills]);

  function toggle(skill) {
    setSelected((previous) => previous.includes(skill)
      ? previous.filter((item) => item !== skill)
      : [...previous, skill]);
    setStatus('');
    setError('');
  }

  async function saveSkills() {
    setSaving(true);
    setError('');
    setStatus('');
    try {
      await api('/api/profile', { method: 'PUT', body: { skills: selected } });
      await reload();
      setStatus('Skills saved. INUA will use them to match opportunities.');
    } catch (saveError) {
      setError(saveError.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <section className="profile-card profile-skills" aria-labelledby="skills-heading">
      <div className="profile-section-heading profile-skills-heading">
        <span className="profile-icon-tile"><Sparkles size={19} aria-hidden="true" /></span>
        <div>
          <h2 id="skills-heading">Your skills</h2>
          <p>Select skills you really have. INUA uses these for job matches.</p>
        </div>
        <label className="profile-search">
          <Search size={17} aria-hidden="true" />
          <span className="sr">Search skills</span>
          <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search skills…" />
        </label>
      </div>
      <div className="profile-category-list" aria-label="Skill categories">
        {categories.map((item) => (
          <button
            type="button"
            key={item}
            className={category === item ? 'profile-category active' : 'profile-category'}
            aria-pressed={category === item}
            onClick={() => setCategory(item)}
          >
            {item}
          </button>
        ))}
      </div>
      <div className="profile-available-skills" aria-label="Available skills">
        {skills.length ? skills.map((skill) => {
          const active = selected.includes(skill);
          return (
            <button
              type="button"
              key={skill}
              className={active ? 'profile-skill selected' : 'profile-skill'}
              aria-pressed={active}
              onClick={() => toggle(skill)}
            >
              {active && <Check size={14} aria-hidden="true" />}
              {skill}
            </button>
          );
        }) : <p className="profile-muted">No skills match that search.</p>}
      </div>
      <div className="profile-selected-skills">
        <h3>Selected skills <span>{selected.length}</span></h3>
        {selected.length ? (
          <div className="profile-selected-list">
            {selected.map((skill) => (
              <button type="button" key={skill} className="profile-skill selected" onClick={() => toggle(skill)} aria-label={`Remove ${skill}`}>
                {skill}<span aria-hidden="true">×</span>
              </button>
            ))}
          </div>
        ) : <p className="profile-muted">Choose the skills you have. You can update them at any time.</p>}
      </div>
      <div className="profile-form-actions">
        <p className="profile-inline-status" role={error ? 'alert' : 'status'}>{error || status}</p>
        <button type="button" className="profile-primary-button" disabled={!hasChanges || saving} onClick={saveSkills}>
          <Check size={16} aria-hidden="true" /> {saving ? 'Saving…' : 'Save skills'}
        </button>
      </div>
    </section>
  );
}
