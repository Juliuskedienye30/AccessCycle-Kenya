# Curriculum upgrade: what to copy where
Copy each file into the same path in your project (overwrite when it exists).

## Changed files (overwrite)
- backend/app/models/__init__.py
- backend/app/routes/__init__.py
- backend/app/__init__.py
- backend/entrypoint.sh
- frontend/src/layouts/AppShell.jsx
- frontend/src/pages/individual/Learn.jsx
- frontend/src/styles/app.css

## New files
- backend/app/models/curriculum.py
- backend/app/routes/curriculum.py
- backend/migrations/versions/*_curriculum_modules_topics_exams.py
- backend/content/*.json (5 course files)
- backend/tests/test_curriculum.py
- frontend/src/components/Markdown.jsx
- frontend/src/pages/individual/Course.jsx, Topic.jsx, ModuleExam.jsx
- frontend/src/tests/markdown.test.jsx
- docs/CURRICULUM.md

## Then
    cd backend && flask --app run db upgrade && flask --app run load-content
    python -m unittest discover -s tests     # 57 tests
    cd ../frontend && npm test && npm run build
In development the content loads automatically when the app starts. In Docker the entrypoint runs `load-content` after migrations.
If your repo differs from the full project I sent earlier, the 7 "changed" files are where you may need to merge by hand (small edits: register the new blueprint and models, add 3 routes and a link).
