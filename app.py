import sqlite3
from pathlib import Path

from flask import Flask, jsonify, send_from_directory


BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "coffee.db"

app = Flask(__name__)


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def create_table():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS coffees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                votes INTEGER NOT NULL DEFAULT 0
            )
            """
        )


def seed_coffees():
    default_coffees = [
        ("Espresso", "A strong and rich coffee served in a small cup."),
        ("Cappuccino", "Espresso with steamed milk and a soft foam layer."),
        ("Latte", "Smooth coffee with more milk and a creamy taste."),
        ("Cold Coffee", "A chilled coffee drink perfect for a warm day."),
    ]

    with get_connection() as connection:
        count = connection.execute("SELECT COUNT(*) FROM coffees").fetchone()[0]
        if count == 0:
            connection.executemany(
                "INSERT INTO coffees (name, description) VALUES (?, ?)",
                default_coffees,
            )


@app.route("/")
def home():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(BASE_DIR, filename)


@app.get("/api/coffees")
def get_coffees():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT id, name, description, votes FROM coffees ORDER BY id"
        ).fetchall()

    return jsonify([dict(row) for row in rows])


@app.post("/api/coffees/<int:coffee_id>/vote")
def vote_coffee(coffee_id):
    with get_connection() as connection:
        connection.execute(
            "UPDATE coffees SET votes = votes + 1 WHERE id = ?",
            (coffee_id,),
        )
        row = connection.execute(
            "SELECT id, name, description, votes FROM coffees WHERE id = ?",
            (coffee_id,),
        ).fetchone()

    if row is None:
        return jsonify({"error": "Coffee item not found"}), 404

    return jsonify(dict(row))


create_table()
seed_coffees()


if __name__ == "__main__":
    app.run(debug=True, port=5002)
