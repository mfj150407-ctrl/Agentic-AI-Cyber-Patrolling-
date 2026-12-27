import tkinter as tk
from tkinter import messagebox

import sqlite3
import hashlib
import secrets
import hmac

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "investigator_accounts.db"

MAX_ATTEMPTS = 5


def connect_db():

    connection = sqlite3.connect(str(DB_PATH))

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            salt TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)

    connection.commit()

    return connection


def hash_password(password, salt):

    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        600000
    ).hex()


def account_exists():

    connection = connect_db()

    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")

    count = cursor.fetchone()[0]

    connection.close()

    return count > 0


def create_account():

    username = username_entry.get().strip()
    password = password_entry.get()
    confirm = confirm_entry.get()

    if not username or not password or not confirm:

        messagebox.showwarning(
            "Missing Information",
            "Complete all fields."
        )

        return

    if len(username) > 50:

        messagebox.showwarning(
            "Invalid Username",
            "Username must be 50 characters or fewer."
        )

        return

    if len(password) < 12:

        messagebox.showwarning(
            "Weak Password",
            "Use at least 12 characters."
        )

        return

    if password != confirm:

        messagebox.showerror(
            "Password Error",
            "Passwords do not match."
        )

        return

    salt = secrets.token_bytes(16).hex()

    password_hash = hash_password(password, salt)

    try:

        connection = connect_db()

        connection.execute(
            """
            INSERT INTO users (
                username, salt, password_hash, role
            )
            VALUES (?, ?, ?, ?)
            """,
            (username, salt, password_hash, "Administrator")
        )

        connection.commit()
        connection.close()

        messagebox.showinfo(
            "Account Created",
            "Administrator account created successfully.\n"
            "You can now log in."
        )

        clear_fields()
        show_login()

    except sqlite3.IntegrityError:

        messagebox.showerror(
            "Account Error",
            "Username already exists."
        )


def clear_fields():

    username_entry.delete(0, tk.END)
    password_entry.delete(0, tk.END)
    confirm_entry.delete(0, tk.END)


failed_attempts = 0


def login():

    global failed_attempts

    username = username_entry.get().strip()
    password = password_entry.get()

    if not username or not password:

        messagebox.showwarning(
            "Missing Information",
            "Enter username and password."
        )

        return

    if failed_attempts >= MAX_ATTEMPTS:

        messagebox.showerror(
            "Access Locked",
            "Too many failed attempts. Restart the application."
        )

        return

    connection = connect_db()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT salt, password_hash, role
        FROM users
        WHERE username = ?
        """,
        (username,)
    )

    user = cursor.fetchone()

    connection.close()

    if user:

        salt, stored_hash, role = user

        entered_hash = hash_password(password, salt)

        valid = hmac.compare_digest(
            entered_hash,
            stored_hash
        )

    else:

        valid = False
        role = None

    if not valid:

        failed_attempts += 1

        remaining = MAX_ATTEMPTS - failed_attempts

        messagebox.showerror(
            "Login Failed",
            f"Invalid username or password.\n"
            f"Attempts remaining: {remaining}"
        )

        password_entry.delete(0, tk.END)

        return

    failed_attempts = 0

    clear_fields()

    show_dashboard(username, role)


def logout():

    show_login()


def show_dashboard(username, role):

    for widget in root.winfo_children():
        widget.destroy()

    tk.Label(
        root,
        text="ACCESS GRANTED",
        font=("Arial", 22, "bold"),
        fg="#00ff99",
        bg="#101820"
    ).pack(pady=35)

    tk.Label(
        root,
        text=f"Welcome, {username}",
        font=("Arial", 15),
        fg="white",
        bg="#101820"
    ).pack(pady=10)

    tk.Label(
        root,
        text=f"Access Role: {role}",
        font=("Arial", 12),
        fg="#00e5ff",
        bg="#101820"
    ).pack(pady=10)

    tk.Label(
        root,
        text="Cyber Intelligence System",
        font=("Arial", 13),
        fg="white",
        bg="#101820"
    ).pack(pady=20)

    tk.Button(
        root,
        text="LOG OUT",
        command=logout,
        font=("Arial", 12, "bold"),
        bg="#b22222",
        fg="white",
        width=20
    ).pack(pady=30)


def clear_screen():

    for widget in root.winfo_children():
        widget.destroy()


def show_setup():

    clear_screen()

    tk.Label(
        root,
        text="CREATE ADMINISTRATOR ACCOUNT",
        font=("Arial", 17, "bold"),
        fg="#00e5ff",
        bg="#101820"
    ).pack(pady=25)

    global username_entry
    global password_entry
    global confirm_entry

    tk.Label(
        root,
        text="Username",
        fg="white",
        bg="#101820"
    ).pack()

    username_entry = tk.Entry(root, width=35)
    username_entry.pack(pady=7)

    tk.Label(
        root,
        text="Password (minimum 12 characters)",
        fg="white",
        bg="#101820"
    ).pack()

    password_entry = tk.Entry(
        root,
        width=35,
        show="*"
    )

    password_entry.pack(pady=7)

    tk.Label(
        root,
        text="Confirm Password",
        fg="white",
        bg="#101820"
    ).pack()

    confirm_entry = tk.Entry(
        root,
        width=35,
        show="*"
    )

    confirm_entry.pack(pady=7)

    tk.Button(
        root,
        text="CREATE ACCOUNT",
        command=create_account,
        bg="#00875a",
        fg="white",
        font=("Arial", 11, "bold")
    ).pack(pady=25)


def show_login():

    clear_screen()

    tk.Label(
        root,
        text="CYBER INTELLIGENCE LOGIN",
        font=("Arial", 19, "bold"),
        fg="#00e5ff",
        bg="#101820"
    ).pack(pady=35)

    global username_entry
    global password_entry

    tk.Label(
        root,
        text="Username",
        fg="white",
        bg="#101820"
    ).pack()

    username_entry = tk.Entry(
        root,
        width=35
    )

    username_entry.pack(pady=10)

    tk.Label(
        root,
        text="Password",
        fg="white",
        bg="#101820"
    ).pack()

    password_entry = tk.Entry(
        root,
        width=35,
        show="*"
    )

    password_entry.pack(pady=10)

    tk.Button(
        root,
        text="LOGIN",
        command=login,
        bg="#007acc",
        fg="white",
        font=("Arial", 12, "bold"),
        width=20
    ).pack(pady=25)


# APPLICATION

root = tk.Tk()

root.title("PHASE 17.2 - INVESTIGATOR AUTHENTICATION")
root.geometry("600x520")
root.configure(bg="#101820")

if account_exists():
    show_login()
else:
    show_setup()

root.mainloop()
