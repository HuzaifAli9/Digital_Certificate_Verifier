"""
Digital Certificate Verification System
Flask + SQLite — minimal single-file backend
"""

from flask import Flask, request, jsonify, render_template, make_response
import sqlite3, os

app = Flask(__name__)

# Disable caching so the preview always loads the latest UI
@app.after_request
def no_cache(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

DB = "certificates.db"

# ── Database ──────────────────────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS certificates (
            id           TEXT PRIMARY KEY,
            student_name TEXT NOT NULL,
            course       TEXT NOT NULL,
            institute    TEXT NOT NULL,
            issue_date   TEXT NOT NULL
        )
    """)
    conn.commit()
    if conn.execute("SELECT COUNT(*) FROM certificates").fetchone()[0] == 0:
        sample = [
            ("BB-1001", "Omar Abdullah",      "Bachelor of Computer Science",        "MIT",            "2024-05-15"),
            ("BB-1002", "Fatima Al-Zahra",  "Diploma in Data Science",             "Stanford",       "2024-06-20"),
            ("BB-1003", "Muhammad Hassan",  "Master of Business Administration",   "Harvard",        "2024-03-10"),
            ("BB-1004", "Aisha Rahman",     "Certificate in Cybersecurity",        "Carnegie Mellon","2024-07-01"),
            ("BB-1005", "Ibrahim Al-Farsi", "Bachelor of Electrical Engineering",  "Caltech",        "2024-04-22"),
            ("BB-1006", "Zainab Khan",      "Diploma in Artificial Intelligence",  "MIT",            "2024-08-05"),
            ("BB-1007", "Yusuf Al-Qadri",   "Master of Data Analytics",            "Stanford",       "2024-02-18"),
            ("BB-1008", "Maryam Siddiqui",  "Certificate in Cloud Computing",      "UC Berkeley",    "2024-09-12"),
            ("BB-1009", "Khalid Al-Mansouri","Bachelor of Information Technology", "Oxford",         "2024-11-03"),
            ("BB-1010", "Noor Ul-Huda",     "Diploma in Web Development",          "MIT",            "2024-10-15"),
            ("BB-1011", "Tariq Farouk",     "Master of Computer Networks",         "Stanford",       "2024-09-28"),
            ("BB-1012", "Ruqayyah Idris",   "Certificate in Machine Learning",     "Harvard",        "2024-08-14"),
            ("BB-1013", "Hamza Al-Rashid",  "Bachelor of Software Engineering",    "Caltech",        "2024-07-22"),
            ("BB-1014", "Sumayya Malik",    "Diploma in Database Administration",  "UC Berkeley",    "2024-06-30"),
            ("BB-1015", "Bilal Qureshi",    "Master of Artificial Intelligence",   "Carnegie Mellon","2024-05-18"),
            ("BB-1016", "Hafsa Nawaz",      "Certificate in Blockchain Technology","MIT",            "2024-04-09"),
            ("BB-1017", "Salman Al-Ghamdi", "Bachelor of Mathematics",             "Princeton",      "2024-03-25"),
            ("BB-1018", "Zaynab Hussain",   "Diploma in Cyber Forensics",          "Stanford",       "2024-02-11"),
            ("BB-1019", "Umar Farooq",      "Master of Cloud Architecture",        "Harvard",        "2024-01-20"),
            ("BB-1020", "Asma Binte Yusuf", "Certificate in IoT Engineering",      "Oxford",         "2024-12-05"),
            ("BB-1021", "Faisal Al-Otaibi", "Bachelor of Robotics Engineering",    "Caltech",        "2024-11-30"),
        ]
        conn.executemany("INSERT INTO certificates VALUES (?,?,?,?,?)", sample)
        conn.commit()
    conn.close()

# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/verify/", methods=["POST"])
def verify():
    data = request.get_json()
    cid  = data.get("certificate_id", "").strip()
    if not cid:
        return jsonify({"error": "Certificate ID required."}), 400
    conn = get_db()
    row  = conn.execute("SELECT * FROM certificates WHERE id=?", (cid,)).fetchone()
    conn.close()
    if row:
        return jsonify({"valid": True, "certificate": {
            "certificate_id": row["id"],
            "student_name":   row["student_name"],
            "course":         row["course"],
            "institute":      row["institute"],
            "issue_date":     row["issue_date"],
        }})
    return jsonify({"valid": False, "message": "Certificate not found in our records."})

@app.route("/bulk-verify/", methods=["POST"])
def bulk_verify():
    ids  = request.get_json().get("ids", [])
    conn = get_db()
    out  = []
    for cid in ids:
        cid = cid.strip()
        if not cid:
            continue
        row = conn.execute("SELECT * FROM certificates WHERE id=?", (cid,)).fetchone()
        out.append({"id": cid, "valid": bool(row),
                    "student_name": row["student_name"] if row else "—",
                    "course":       row["course"]       if row else "—"})
    conn.close()
    return jsonify({"results": out})

# ── Run ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
