# Course curriculum: how it works and how to add content
## Structure
Course -> Module -> Topic (Markdown notes + exercises) -> Module exam. One JSON file per course in `backend/content/`.
A module is **available** to learners only when every topic has notes and the module has an exam. Modules that are only outlined show their planned topics and say "notes being written"; they cannot be opened or examined. Nothing is faked.

## JSON format
```json
{"course": "Computer Basics",
 "modules": [{
   "title": "Module title", "summary": "One or two sentences.", "pass_mark": 70,
   "topics": [{
     "title": "Topic title",
     "notes": "## Sub-heading\nText with **bold**.\n- list item\n1. numbered step",
     "exercises": [
       {"type": "choice", "q": "Question?", "options": ["a", "b", "c"], "answer": 1, "explain": "Why."},
       {"type": "practice", "task": "Do this and write what happened.", "model_answer": "A good answer looks like this."}]}],
   "exam": [{"q": "Question?", "options": ["a", "b", "c"], "answer": 0, "explain": "Why."}]}]}
```
`answer` is the zero-based position of the correct option. The course name must match a course already in the database.

## Adding or finishing a module
1. Open the course file, find the outlined module (topics with only a `title`).
2. Write `notes` and `exercises` for every topic, and an `exam` of 8 to 15 questions.
3. Run `python -m unittest discover -s tests` (the content test checks every answer index) then `flask --app run load-content`.
Reloading keeps learner progress because modules and topics are matched by position. Do not reorder modules or topics that learners have already started.

## Learner rules enforced by the server
- Choice exercises are marked on the server; correct answers are never sent to the browser before answering.
- A practice task counts once the learner writes a real attempt (10+ characters); the model answer is then shown to compare.
- A topic can be completed only when all its exercises are done. The exam opens when all topics are complete. Exam attempts are limited to 20 per day.
- Passing every module of a course (all modules written) adds the course skills to the learner's profile. Until then the short Quick start lessons still grant skills.

## Current content
60 modules in 5 courses (12 each). **Fully written (8 modules, 40 topics, about 5,210 words of notes, 91 exercises, 64 exam questions):** Computer Basics modules 1 to 4 (computer parts, files and storage, Windows and its accessibility settings, typing and voice typing), and module 1 of Digital Marketing, Graphic Design, Digital Freelancing and Online Business. The other 52 modules are outlined (their planned topics are listed) and still need notes, exercises and exams. Content should be reviewed by a subject expert and by learners before launch. Windows steps (shortcuts, menu names) differ slightly between versions; the notes say so.
