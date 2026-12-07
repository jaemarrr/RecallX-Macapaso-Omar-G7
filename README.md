# RecallX

Active-recall study app (Django + PostgreSQL/Supabase) deployed on Render.

- **Live Deployment Link:** https://recallx-macapaso-omar-g7.onrender.com
- **GitHub Repository:** https://github.com/jaemarrr/RecallX-Macapaso-Omar-G7

## Test Accounts (For Evaluation)
* **Student Role:**
  * Username: `erika`
  * Password: `<erikagwapa>`
* **Admin Role:**
  * Username: `<admin>`
  * Password: `<omargwapo>`

## Core Feature: Decks, Flashcards, and Study Sessions
Students create decks, add flashcards, and run study sessions. Each session quizzes cards that are due (question first, reveal answer, mark "I got it" / "I missed it"). Answers move cards between Leitner boxes (1–5) and schedule the next review date. Admins view system statistics and can inspect or delete any deck.

Standard features: registration, login/logout, role-based dashboards (Student / Admin), user profile, and custom 404/500 error pages.

## Local Setup
1. `python -m venv venv` and activate it
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set `SECRET_KEY` and `DATABASE_URL` (Supabase connection string)
4. `python manage.py migrate`
5. `python manage.py createsuperuser` (grants Admin role)
6. `python manage.py runserver`

## Deployment Steps Followed (Render + Supabase)
1. Provisioned a hosted PostgreSQL database on Supabase (`ap-southeast-1`) and configured `DATABASE_URL` with SSL (`sslmode=require`).
2. Installed `gunicorn`, `whitenoise`, and `dj-database-url` in `requirements.txt` and configured `STATIC_ROOT` with `CompressedManifestStaticFilesStorage`.
3. Configured production settings in `recallx/settings.py` (`DEBUG` via environment variable, `ALLOWED_HOSTS`, and `CSRF_TRUSTED_ORIGINS` for `.onrender.com`) along with custom `404.html` and `500.html` templates.
4. Created `build.sh` to run `pip install -r requirements.txt`, `python manage.py collectstatic --no-input`, and `python manage.py migrate`.
5. Merged `deploy/production-settings` into `develop` and `main` via Pull Requests.
6. Deployed `RecallX-Macapaso-Omar-G7` (`main` branch) on Render using `gunicorn recallx.wsgi:application` and environment variables (`SECRET_KEY`, `DEBUG=False`, `DATABASE_URL`, `PYTHON_VERSION=3.12.7`).