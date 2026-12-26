# Pushtibondhu backend (users, logs, foods)

    python3 -m venv .venv
    source .venv/bin/activate          # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python -m uvicorn app.main:app --reload

Open http://127.0.0.1:8000 for the app and /docs for the API.
The first start creates the tables and loads data/Food-db.csv.

Settings (.env): DATABASE_URL (empty = local SQLite), ADMIN_EMAILS.
The app page is frontend/index.html. Food photos come from Pixabay in the browser.
Before going public, use HTTPS and limit CORS to your own address.

## Project structure

    app/
      main.py       API entry point
      core/         database and authentication
      models/       database tables
      schemas/      request validation
      services/     summaries and nutrition logic
      routers/      sync endpoints
    frontend/       web page
    data/           food dataset
    intelligence/ standalone AI modules, not yet connected to the web app (see intelligence/README.md)
