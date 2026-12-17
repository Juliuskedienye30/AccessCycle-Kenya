# INUA AI: Competition kit
Fill every **[bracket]** with your own facts before you present. Do not present anything as true that you have not tested.

## 1. One sentence
INUA AI is an accessible AI companion that adapts to how a person with a disability prefers to communicate, then guides them from a goal ("I need a remote job" or "I want to start a business") to learning, a truthful CV, interview practice and a confirmed application.

## 2. The 30-second pitch
"Most platforms ask people with disabilities to adapt to the platform. INUA adapts to the person. You tell it how you want to work: listening, simple words, fewer taps, Kiswahili. Then you tell it your goal. It finds real jobs that match your skills, shows the gap, teaches the missing skill, builds a CV that never invents anything, practises the interview with you and prepares your application. You stay in control: nothing is sent without your confirmation. And if the AI is down, the core still works."

## 3. Problem, solution, why now
- **Problem.** Digital barriers sit between talent and opportunity: hard-to-read adverts, lessons that ignore how people communicate, long forms, many steps. [Add one verified statistic about disability and employment or digital access in Kenya, with its source.]
- **Solution.** One AI layer and one profile across Learn, Work and Grow. Preferences, not diagnoses, shape every screen.
- **Why now.** AI that can use tools and read images can finally do the reading, searching and drafting that exhaust people, while the person decides.

## 4. What makes INUA different (say these, they are all built)
1. Preferences instead of disability labels, and they change the product (simple text, read-aloud, larger text, fewer items, step-by-step AI).
2. A tool-using AI agent that works on real data, not a chatbot. It has no power to apply, decline or delete.
3. Truth rules in code: the CV never invents; missing information is flagged; every application needs the person's confirmation.
4. Fair hiring: employers see skills and match only; contact details appear after a shortlist; declining needs a human reason.
5. Hands-free voice commands ("open jobs", "read this page", "larger text") plus one-tap modes: Listening, Easy reading, Fewer taps.
6. A deep curriculum with notes, exercises, module exams and certificates anyone can verify online.
7. Graceful failure: without the AI service it falls back to rules and says so; it never fabricates.

## 5. Judging criteria map
| Criterion | Evidence in INUA |
|---|---|
| Innovation | Preference-driven AI agent with tool use; hands-free control; truthful-by-design CV |
| Impact | Learn to earn path: skills, jobs, enterprise, verified certificates |
| Accessibility | Preferences applied across the app, voice commands, read-aloud, keyboard, contrast, text size, simple language |
| Use of AI | Agent with 12 controlled tools, poster reading, simplify/translate, interview feedback, employer wording help |
| Feasibility | Working app, 74 backend tests (on SQLite and PostgreSQL) and 34 frontend tests, dependency audits clean, axe-core accessibility rules clean on 35 pages, migrations, Docker, CI |
| Safety and ethics | No fabricated output, human confirmation, privacy, no disability-based ranking |
| Sustainability | [Your model, see section 8] |

## 6. Three-minute live demo (use `flask --app run seed-demo`, password `demo-inua-2026`)
1. (0:00) Open as **learner@demo.inua** on a phone-size window. Show Profile: tap **Fewer taps mode**; note text and layout change. Say "open jobs" (voice command).
2. (0:40) Home: type or speak "I need a remote job". Point out "INUA used: search_jobs" (needs an AI key; otherwise rules answer and say so).
3. (1:00) Open a job: match, gap, "Explain this job to me", the review-and-apply box (do not tick it yet).
4. (1:25) Learn: open Computer Basics, show a topic with notes and exercises, a module exam and the verified **certificate**. Open the verification link in a private window.
5. (2:00) CV: show "I don't have this information yet" instead of invented text.
6. (2:15) Switch to **employer@demo.inua**: Candidates show skills only, contact appears after shortlist, declining needs a reason.
7. (2:40) Close on the one-sentence pitch. Mention honestly what is not built (section 7).
**Always have a 2-minute screen recording as backup.**

## 7. Honest limits (say them first, judges trust it)
Sign-language translation is not built and not claimed. Voice commands need a browser with speech recognition. Poster reading, translation and AI chat need an AI service key. Of 60 planned course modules, 8 are fully written (about 5,200 words of notes, 91 exercises, 64 exam questions); the rest are outlined and say so in the app. No testing with disabled users yet [update after testing]. No security audit yet.

## 8. Business model and roadmap [adapt to your real plans]
Free for learners. Possible income: verified employer listings and recruitment services, NGO and county training contracts, corporate inclusion programmes. Roadmap: finish courses with subject experts, Kiswahili interface, sign-language partnerships with deaf organisations, employer messaging, offline-friendly mode.

## 9. Questions judges will ask
- **"What if the AI is wrong?"** It cannot change money or applications. Facts come from the database, the CV uses only what the user typed, everything important is reviewed and confirmed, failures are shown honestly.
- **"Is my data safe?"** Passwords are hashed, sessions can be revoked, accounts can be deleted by the user, employers never see accessibility preferences, admin AI statistics are counts only. A professional security review is still to do.
- **"Does it work for deaf users?"** Text, captions and read-aloud help, but we do not translate sign language and will not claim it until we have partners and verified resources.
- **"Will people with low data or old phones manage?"** [Test on a low-end phone and slow connection and report real results.]
- **"How will you reach users?"** [Disabled persons' organisations, vocational centres, county offices, employer partners.]
- **"How do you measure success?"** Tasks completed without help, lessons and exams passed, applications prepared, businesses planned, and user satisfaction scores from testing.

## 10. Evidence plan: do this before judging
1. Test with 5 to 8 people with different needs (vision, hearing, motor, cognitive, speech). Get consent. Give them tasks: find a job, finish a lesson, build a CV.
2. Record: task success, time, where they got stuck, one quote, a 1-to-5 satisfaction score. Fix the top three problems and show the change.
3. Add their feedback (with permission) to your pitch. Real evidence beats any feature list.
4. Put a real AI key in `backend/.env`, rehearse the demo twice, and test on the actual venue Wi-Fi.
