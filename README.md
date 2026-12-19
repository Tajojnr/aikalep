# AI-KAELP

AI-KAELP is a Flask-based Kanuri-assisted school administration and learning platform.

## Requirements

- Python 3.10 or newer
- SQLite 3

## Setup

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `SECRET_KEY` in `.env` to a long random value. Add `OPENAI_API_KEY` only if the optional OpenAI assistant is required.

The default install does not include local neural-model packages or model weights. The translator uses its included dictionary when those are unavailable. To enable local neural translation, install `requirements-models.txt` and provide the model files separately under `model/kanuri_mt5`; model weights are intentionally excluded from Git.

## Run

```powershell
$env:FLASK_ENV="development"
python app.py
```

The application listens on `http://127.0.0.1:5001`.

For production, set `FLASK_ENV=production` and run:

```powershell
gunicorn --bind 0.0.0.0:5001 --workers 2 --timeout 120 app:app
```

SQLite databases are local runtime data and are intentionally excluded from Git. Provision `school.db` securely before running the production dataset, and back it up before migrations or bulk imports.

## Private presentation demo

The presentation dataset is kept in a separate `school_demo.db` copy; the seeder does not write to `school.db`. Set the following values in your untracked `.env` before seeding:

- `DEMO_PASSWORD_SUFFIX`: the suffix for teacher and LGEA demo passwords.
- `DEMO_MASTER_PASSWORD`: the master demo account password.
- `DEMO_SOURCE_DB` and `DEMO_DB_PATH`: optional paths; defaults are `school.db` and `school_demo.db`.

Seed and run the demo from PowerShell:

```powershell
python seed_demo_data.py
$env:AI_KAELP_DB="school_demo.db"
python app.py
```

Teacher logins use `teacher1@bosubeb.com` through `teacher27@bosubeb.com`; each password is the matching `teacherN` prefix plus `DEMO_PASSWORD_SUFFIX`. LGEA login names are derived from their LGEA name and use the same suffix. The master account is `bosubeb@gmail.com` and uses `DEMO_MASTER_PASSWORD`. Passwords are stored as hashes.

The seeder creates 400 synthetic pupils per LGEA (10,800 total), 27 synthetic teacher accounts, LGEA accounts, and sample workflow records. It adds one clearly named synthetic showcase school per LGEA and leaves the copied school inventory unchanged. The state overview separates source school records from showcase schools and identifies pupil totals as synthetic, not official enrollment statistics. Keep this presentation environment private and do not use the demo credentials for production.
