from flask import Flask, render_template, request, redirect, session
import sqlite3
import pickle
import os
import re
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ===============================
# DATABASE INIT
# ===============================
def init_db():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT DEFAULT 'user'
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        url TEXT,
        result TEXT
    )
    """)

    # Create default admin
    cursor.execute("SELECT * FROM users WHERE username=?", ("admin",))
    if not cursor.fetchone():
        admin_pass = generate_password_hash("admin123")
        cursor.execute(
            "INSERT INTO users (username,password,role) VALUES (?,?,?)",
            ("admin", admin_pass, "admin")
        )

    conn.commit()
    conn.close()

init_db()

# ===============================
# LOAD MODEL
# ===============================
model = None
if os.path.exists("url_model.pkl"):
    try:
        with open("url_model.pkl", "rb") as f:
            model = pickle.load(f)
        print("✅ Model Loaded Successfully")
    except:
        print("❌ Error loading model")
else:
    print("❌ Model file not found! Train model first.")

# ===============================
# FEATURE EXTRACTION
# ===============================
def extract_features(url):
    suspicious_keywords = ["login", "verify", "secure", "update", "bank", "account"]

    return [[
        len(url),
        url.count('.'),
        url.count('-'),
        url.count('@'),
        url.count('?'),
        url.count('='),
        1 if url.startswith("https") else 0,
        1 if any(word in url.lower() for word in suspicious_keywords) else 0
    ]]

# ===============================
# LOGIN
# ===============================
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
        cursor.execute("SELECT password, role FROM users WHERE username=?", (username,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[0], password):
            session["username"] = username
            session["role"] = user[1]

            if user[1] == "admin":
                return redirect("/admin")
            else:
                return redirect("/dashboard")
        else:
            return render_template("login.html", error="Invalid Credentials!")

    return render_template("login.html")

# ===============================
# REGISTER
# ===============================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        hashed_password = generate_password_hash(password)

        try:
            conn = sqlite3.connect("users.db")
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username,password,role) VALUES (?,?,?)",
                (username, hashed_password, "user")
            )
            conn.commit()
            conn.close()
            return redirect("/")
        except:
            return render_template("register.html", error="Username already exists!")

    return render_template("register.html")

# ===============================
# USER DASHBOARD
# ===============================
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "username" not in session:
        return redirect("/")

    result = None
    confidence = None

    if request.method == "POST":
        url = request.form.get("url")

        if not url:
            return render_template("dashboard.html", result="Enter valid URL")

        if model is None:
            return render_template("dashboard.html", result="Model not loaded!")

        features = extract_features(url)
        prediction = model.predict(features)[0]
        prob = model.predict_proba(features)[0]

        # If your dataset reversed labels, swap here
        if prediction == 1:
            result = "⚠ Phishing Website"
            confidence = round(prob[1] * 100, 2)
        else:
            result = "✅ Safe Website"
            confidence = round(prob[0] * 100, 2)

        # Save history
        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO history (username,url,result) VALUES (?,?,?)",
            (session["username"], url, result)
        )
        conn.commit()
        conn.close()

    return render_template("dashboard.html", result=result, confidence=confidence)

# ===============================
# ADMIN PANEL
# ===============================
@app.route("/admin")
def admin():
    if "username" not in session or session.get("role") != "admin":
        return "Access Denied!"

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM history")
    total_scans = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM history WHERE result LIKE '%Safe%'")
    safe_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM history WHERE result LIKE '%Phishing%'")
    phishing_count = cursor.fetchone()[0]

    cursor.execute("SELECT username,url,result FROM history ORDER BY id DESC")
    history = cursor.fetchall()

    conn.close()

    return render_template(
        "admin.html",
        total_users=total_users,
        total_scans=total_scans,
        safe_count=safe_count,
        phishing_count=phishing_count,
        history=history
    )

# ===============================
# LOGOUT
# ===============================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ===============================
# RUN
# ===============================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)