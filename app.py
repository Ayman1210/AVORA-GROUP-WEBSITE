from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DATABASE = Path(__file__).with_name("buildora.db")


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def create_table():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS enquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL,
                service TEXT NOT NULL,
                message TEXT NOT NULL
            )
        """)


@app.route("/")
def home():
    return render_template("index.html")



@app.route("/enquiry", methods=["POST"])
def enquiry():

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    phone = request.form.get("phone", "").strip()
    service = request.form.get("service", "").strip()
    message = request.form.get("message", "").strip()

    if not all([name, email, phone, service, message]):
        flash("Please complete every field.", "error")
        return redirect(url_for("home") + "#contact")

    if not phone.isdigit() or len(phone) != 10:
        flash("Please enter a valid 10-digit phone number.", "error")
        return redirect(url_for("home") + "#contact")

    with get_db() as db:
        db.execute(
            """INSERT INTO enquiries (name, email, phone, service, message)
               VALUES (?, ?, ?, ?, ?)""",
            (name, email, phone, service, message)
        )

    flash("Thank you! Your enquiry has been saved.", "success")
    return redirect(url_for("home") + "#contact")


@app.route("/admin/enquiries")
def enquiries():
    # Demo admin page. Add authentication before publishing this website.
    with get_db() as db:
        rows = db.execute("SELECT * FROM enquiries ORDER BY id DESC").fetchall()
    return render_template("enquiries.html", enquiries=rows)

if __name__ == "__main__":
    create_table()
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)