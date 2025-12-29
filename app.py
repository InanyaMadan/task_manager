from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")

def get_db():
    return sqlite3.connect(DB_PATH)

# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT id, password FROM users WHERE username=?", (username,))
        user = cur.fetchone()

        if user and check_password_hash(user[1], password):
            session["user_id"] = user[0]
            return redirect("/dashboard")
        else:
            error = "Invalid username or password"

    return render_template("login.html", error=error)
# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])

        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password)
            )
            db.commit()
            return redirect("/")
        except:
            error = "Username already exists"

    return render_template("register.html", error=error)

# ---------------- DASHBOARD ----------------
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user_id" not in session:
        return redirect("/")

    db = get_db()
    cur = db.cursor()

    if request.method == "POST":
        task = request.form["task"]
        cur.execute(
            "INSERT INTO tasks (user_id, title, is_done) VALUES (?, ?, 0)",
            (session["user_id"], task)
        )
        db.commit()

    cur.execute("SELECT id, title, is_done FROM tasks WHERE user_id=?", (session["user_id"],))
    tasks = cur.fetchall()

    cur.execute("SELECT COUNT(*) FROM tasks WHERE user_id=?", (session["user_id"],))
    total = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM tasks WHERE user_id=? AND is_done=1", (session["user_id"],))
    done = cur.fetchone()[0]

    return render_template("dashboard.html", tasks=tasks, total=total, done=done)

# ---------------- DONE ----------------
@app.route("/done/<int:task_id>")
def done(task_id):
    db = get_db()
    db.execute("UPDATE tasks SET is_done=1 WHERE id=?", (task_id,))
    db.commit()
    return redirect("/dashboard")

# ---------------- DELETE ----------------
@app.route("/delete/<int:task_id>")
def delete(task_id):
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    db.commit()
    return redirect("/dashboard")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
