# AquaSave — integrated Flask website

## Project layout

- `backend/app.py` — Flask application and JSON API
- `backend/aquasave.db` — SQLite database
- `templates/` — pages rendered by Flask
- `static/css/` and `static/js/` — frontend assets

## Run locally (Windows PowerShell)

1. Open this folder in VS Code.
2. Open the VS Code terminal.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt and run:
   ` .venv\Scripts\activate.bat `

4. Install dependencies:

   ```powershell
   py -m pip install -r requirements.txt
   ```

5. Start the website from the project root:

   ```powershell
   py backend/app.py
   ```

6. Open **http://127.0.0.1:5000** in your browser.

## First test

1. Select Login, then Create Account.
2. Register with a valid email and a password of at least 8 characters.
3. Log in.
4. Add an activity, litres, and date in the dashboard.
5. Confirm the dashboard total, weekly chart, and recent readings update.

## Important notes

- The app uses Flask's same-origin sessions; do not open the HTML files directly or use VS Code Live Server.
- The existing SQLite database is retained. Existing historical usage rows with no `user_id` remain unassigned and are not shown in personal accounts.
- Set a strong `AQUASAVE_SECRET_KEY` environment variable before deployment. The built-in fallback is for local development only.
- Run with `debug=True` only on your own development machine. Use a production WSGI server and HTTPS for deployment.
- The current app accepts manually entered readings; it does not connect to physical meters or provide verified sensor-based leak detection.
