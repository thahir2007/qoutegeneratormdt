# Quote Generator with History

A full-stack web application built with **Python (Flask)**, **SQLite**, and **HTML/CSS/Vanilla JS**. Fetches random quotes from an external public API (`DummyJSON Quotes` / `ZenQuotes` with offline fallback), displays them dynamically, and persists every viewed quote inside a local SQLite database as history.

## Tech Stack
- **Backend:** Python, Flask, `requests`
- **Database:** SQLite (`quotes.db`, auto-created on startup)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (`fetch` API)

## How to Run Locally
1. Extract this folder and open a terminal inside `quote-generator-with-history`.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the Flask server:
   ```bash
   python app.py
   ```
4. Open `http://127.0.0.1:5000` in your browser and click **Generate New Quote**.

## API Endpoints
- **`POST /api/quotes/generate`** — Calls an external quotes API via Python `requests`, saves the returned quote into the SQLite `quote_history` table, and returns it (`201 Created`).
- **`GET /api/quotes/history`** — Fetches all previously generated quotes ordered most recent first (`200 OK`).
- **`DELETE /api/quotes/history`** — Clears all saved quote history (`200 OK`).
