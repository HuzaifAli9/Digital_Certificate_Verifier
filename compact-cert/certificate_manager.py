"""
Certificate Manager Script
Allows viewing, adding, editing, and deleting certificates in the SQLite database.
"""

import sqlite3

DB = "certificates.db"

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def view_all_certificates():
    conn = get_db()
    rows = conn.execute("SELECT * FROM certificates").fetchall()
    conn.close()
    if not rows:
        print("No certificates found.")
        return
    print("Certificates:")
    for row in rows:
        print(f"ID: {row['id']}, Name: {row['student_name']}, Course: {row['course']}, Institute: {row['institute']}, Date: {row['issue_date']}")

def view_certificate(cid):
    conn = get_db()
    row = conn.execute("SELECT * FROM certificates WHERE id=?", (cid,)).fetchone()
    conn.close()
    if row:
        print(f"ID: {row['id']}")
        print(f"Name: {row['student_name']}")
        print(f"Course: {row['course']}")
        print(f"Institute: {row['institute']}")
        print(f"Issue Date: {row['issue_date']}")
    else:
        print("Certificate not found.")

def add_certificate(cid, name, course, institute, date):
    conn = get_db()
    try:
        conn.execute("INSERT INTO certificates VALUES (?,?,?,?,?)", (cid, name, course, institute, date))
        conn.commit()
        print("Certificate added successfully.")
    except sqlite3.IntegrityError:
        print("Certificate ID already exists.")
    conn.close()

def edit_certificate(cid, name=None, course=None, institute=None, date=None):
    conn = get_db()
    updates = []
    params = []
    if name:
        updates.append("student_name=?")
        params.append(name)
    if course:
        updates.append("course=?")
        params.append(course)
    if institute:
        updates.append("institute=?")
        params.append(institute)
    if date:
        updates.append("issue_date=?")
        params.append(date)
    if not updates:
        print("No changes specified.")
        conn.close()
        return
    params.append(cid)
    query = f"UPDATE certificates SET {', '.join(updates)} WHERE id=?"
    conn.execute(query, params)
    conn.commit()
    if conn.total_changes > 0:
        print("Certificate updated successfully.")
    else:
        print("Certificate not found.")
    conn.close()

def delete_certificate(cid):
    conn = get_db()
    conn.execute("DELETE FROM certificates WHERE id=?", (cid,))
    conn.commit()
    if conn.total_changes > 0:
        print("Certificate deleted successfully.")
    else:
        print("Certificate not found.")
    conn.close()

if __name__ == "__main__":
    while True:
        print("\nCertificate Manager")
        print("1. View all certificates")
        print("2. View specific certificate")
        print("3. Add certificate")
        print("4. Edit certificate")
        print("5. Delete certificate")
        print("6. Exit")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            view_all_certificates()
        elif choice == "2":
            cid = input("Enter certificate ID: ").strip()
            view_certificate(cid)
        elif choice == "3":
            cid = input("ID: ").strip()
            name = input("Name: ").strip()
            course = input("Course: ").strip()
            institute = input("Institute: ").strip()
            date = input("Issue Date (YYYY-MM-DD): ").strip()
            add_certificate(cid, name, course, institute, date)
        elif choice == "4":
            cid = input("ID to edit: ").strip()
            print("Leave blank to keep current value.")
            name = input("New Name: ").strip() or None
            course = input("New Course: ").strip() or None
            institute = input("New Institute: ").strip() or None
            date = input("New Date: ").strip() or None
            edit_certificate(cid, name, course, institute, date)
        elif choice == "5":
            cid = input("ID to delete: ").strip()
            confirm = input("Are you sure? (y/n): ").strip().lower()
            if confirm == "y":
                delete_certificate(cid)
        elif choice == "6":
            break
        else:
            print("Invalid choice.")