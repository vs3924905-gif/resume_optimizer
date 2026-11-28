# AI Resume Optimizer and Job Matching System

## Run on Windows
1. Install Python 3.12 or newer (tick "Add Python to PATH").
2. Unzip this folder.
3. Double-click `run_app.bat`. The first run needs internet and takes a few minutes.
4. The app opens in your browser at http://localhost:8501. If Streamlit asks for an email, press Enter.
5. To stop it, close the black window.

## Accounts
Create an account with an email address, mobile number, or both, then log in with either identifier and your password. User records are stored in the local `users.db` SQLite database beside `app.py`; passwords are stored as salted PBKDF2 hashes, not plaintext. Keep this database private and back it up if you need to preserve accounts.

## Run on Mac or Linux
    ./run_app.sh

## Try it
Upload `samples/sample_resume.txt` and paste the two sample job descriptions.

## Test
    venv\Scripts\activate          (Mac/Linux: . venv/bin/activate)
    python -m pytest -q

## Files
- app.py        : web interface
- auth.py       : SQLite account registration and login
- users.db      : local account database (created automatically)
- engine.py     : file reading, EviMatch scoring, copy guard, EGRO optimizer
- skills.py     : list of 93 software skills
- test_engine.py: automated tests
- test_auth.py  : authentication tests

## How the score works
score = a * skill coverage + (1 - a) * text similarity (experience lines vs job)
A skill shown in an experience line counts 1; a skill only listed counts 0.4 (0 in strict mode).

## Limitations
- Recognises only the software skills in skills.py.
- Rule-based NLP and TF-IDF; no deep learning model or LLM.
- Cannot verify whether claims are true; invented experience raises the score.
- Equal skill weights and TF-IDF fitted on your inputs, so scores differ from the paper.
- Scanned PDFs are not supported. English only.
- No fairness audit. Not for real hiring decisions.
