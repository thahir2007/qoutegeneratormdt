import random
import sqlite3
from datetime import datetime
import requests
from flask import Flask, render_template, jsonify

app = Flask(__name__)
DB_NAME = "quotes.db"

FALLBACK_QUOTES = [
    {"quote": "Simplicity is the soul of efficiency.", "author": "Austin Freeman"},
    {"quote": "First, solve the problem. Then, write the code.", "author": "John Johnson"},
    {"quote": "Make it work, make it right, make it fast.", "author": "Kent Beck"},
    {"quote": "Code is like humor. When you have to explain it, it’s bad.", "author": "Cory House"},
    {"quote": "The best way to predict the future is to invent it.", "author": "Alan Kay"},
]


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS quote_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quote TEXT NOT NULL,
            author TEXT NOT NULL,
            source TEXT NOT NULL,
            viewed_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def fetch_external_quote():
    # Primary external API: DummyJSON Quotes (reliable JSON response)
    try:
        resp = requests.get("https://dummyjson.com/quotes/random", timeout=5)
        resp.raise_for_status()
        data = resp.json()
        if data.get("quote") and data.get("author"):
            return {
                "quote": data["quote"].strip(),
                "author": data["author"].strip(),
                "source": "DummyJSON API",
            }
    except Exception:
        pass

    # Secondary external API: ZenQuotes
    try:
        resp = requests.get("https://zenquotes.io/api/random", timeout=5)
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, list) and len(data) > 0 and data[0].get("q"):
            return {
                "quote": data[0]["q"].strip(),
                "author": data[0].get("a", "Unknown").strip(),
                "source": "ZenQuotes API",
            }
    except Exception:
        pass

    # Graceful offline fallback if external network is unreachable
    chosen = random.choice(FALLBACK_QUOTES)
    return {
        "quote": chosen["quote"],
        "author": chosen["author"],
        "source": "Local Fallback",
    }


@app.route("/")
def index():
    return render_template("index.html")


# Fetch a new quote from external API, store in SQLite history, and return it
@app.route("/api/quotes/generate", methods=["POST"])
def generate_quote():
    fetched = fetch_external_quote()
    viewed_at = datetime.now().strftime("%d %b %Y, %I:%M:%S %p")

    conn = get_db_connection()
    cursor = conn.execute(
        "INSERT INTO quote_history (quote, author, source, viewed_at) VALUES (?, ?, ?, ?)",
        (fetched["quote"], fetched["author"], fetched["source"], viewed_at),
    )
    quote_id = cursor.lastrowid
    conn.commit()
    conn.close()

    saved_quote = {
        "id": quote_id,
        "quote": fetched["quote"],
        "author": fetched["author"],
        "source": fetched["source"],
        "viewed_at": viewed_at,
    }
    return jsonify({"quote": saved_quote}), 201


# Retrieve all previously viewed quotes from SQLite
@app.route("/api/quotes/history", methods=["GET"])
def get_history():
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT id, quote, author, source, viewed_at FROM quote_history ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return jsonify({"history": [dict(r) for r in rows]}), 200


# Clear quote history
@app.route("/api/quotes/history", methods=["DELETE"])
def clear_history():
    conn = get_db_connection()
    conn.execute("DELETE FROM quote_history")
    conn.commit()
    conn.close()
    return jsonify({"message": "History cleared"}), 200


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
