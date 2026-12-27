import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import requests
import hashlib
import threading
import uuid
from datetime import datetime, timezone
from urllib.parse import urlparse

DB_PATH = "website_monitor.db"
MAX_BYTES = 1024 * 1024


def initialize_database():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS websites (
                id TEXT PRIMARY KEY,
                url TEXT UNIQUE,
                last_hash TEXT,
                last_status INTEGER,
                last_checked TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT,
                status INTEGER,
                content_hash TEXT,
                result TEXT,
                checked_at TEXT
            )
        """)


class WebsiteMonitor:

    def __init__(self, root):
        self.root = root
        self.root.title("AGENTIC AI - WEBSITE MONITORING")
        self.root.geometry("1050x650")
        self.root.configure(bg="#101820")

        self.busy = False

        self.build_interface()
        self.load_websites()

    def build_interface(self):

        tk.Label(
            self.root,
            text="AUTOMATED WEBSITE MONITORING",
            font=("Arial", 21, "bold"),
            bg="#101820",
            fg="#00E5FF"
        ).pack(pady=15)

        input_frame = tk.Frame(
            self.root,
            bg="#182630",
            padx=15,
            pady=15
        )
        input_frame.pack(fill="x", padx=20)

        tk.Label(
            input_frame,
            text="Website URL:",
            bg="#182630",
            fg="white"
        ).pack(side="left")

        self.url_entry = tk.Entry(
            input_frame,
            width=65
        )
        self.url_entry.pack(side="left", padx=10)

        tk.Button(
            input_frame,
            text="ADD WEBSITE",
            command=self.add_website,
            bg="#007C91",
            fg="white"
        ).pack(side="left")

        table_frame = tk.Frame(
            self.root,
            bg="#101820"
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=15
        )

        columns = (
            "ID",
            "Website",
            "Status",
            "Last Checked",
            "Result"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for col in columns:
            self.table.heading(col, text=col)

        self.table.column("ID", width=70)
        self.table.column("Website", width=350)
        self.table.column("Status", width=100)
        self.table.column("Last Checked", width=200)
        self.table.column("Result", width=180)

        self.table.pack(fill="both", expand=True)

        buttons = tk.Frame(
            self.root,
            bg="#101820"
        )
        buttons.pack(pady=10)

        tk.Button(
            buttons,
            text="CHECK SELECTED",
            command=self.check_selected,
            bg="#168A55",
            fg="white",
            width=20
        ).pack(side="left", padx=8)

        tk.Button(
            buttons,
            text="CHECK ALL",
            command=self.check_all,
            bg="#007C91",
            fg="white",
            width=20
        ).pack(side="left", padx=8)

        tk.Button(
            buttons,
            text="REFRESH",
            command=self.load_websites,
            bg="#5B4B9A",
            fg="white",
            width=15
        ).pack(side="left", padx=8)

        self.status_label = tk.Label(
            self.root,
            text="Ready",
            bg="#101820",
            fg="#FFD166",
            font=("Arial", 11)
        )
        self.status_label.pack(pady=10)

    # ---------------- ADD WEBSITE ----------------

    def add_website(self):

        url = self.url_entry.get().strip()

        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            messagebox.showerror(
                "Invalid URL",
                "Enter a valid HTTP or HTTPS URL."
            )
            return

        try:
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute("""
                    INSERT INTO websites
                    (id, url, last_hash, last_status, last_checked)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    str(uuid.uuid4()),
                    url,
                    None,
                    None,
                    None
                ))

            self.url_entry.delete(0, "end")
            self.load_websites()

            messagebox.showinfo(
                "Added",
                "Website added for monitoring."
            )

        except sqlite3.IntegrityError:
            messagebox.showwarning(
                "Already Exists",
                "This website is already being monitored."
            )

    # ---------------- LOAD WEBSITES ----------------

    def load_websites(self):

        for item in self.table.get_children():
            self.table.delete(item)

        with sqlite3.connect(DB_PATH) as conn:
            rows = conn.execute("""
                SELECT id, url, last_status,
                last_checked, last_hash
                FROM websites
                ORDER BY url
            """).fetchall()

        for row in rows:

            result = "Not checked"

            if row[4]:
                result = "Baseline recorded"

            self.table.insert(
                "",
                "end",
                values=(
                    row[0][:8],
                    row[1],
                    row[2] if row[2] is not None else "-",
                    row[3] or "-",
                    result
                )
            )

    # ---------------- CHECK SELECTED ----------------

    def check_selected(self):

        selection = self.table.selection()

        if not selection:
            messagebox.showwarning(
                "Select Website",
                "Select a website first."
            )
            return

        if self.busy:
            return

        url = self.table.item(
            selection[0], "values"
        )[1]

        self.start_checks([url])

    # ---------------- CHECK ALL ----------------

    def check_all(self):

        if self.busy:
            return

        with sqlite3.connect(DB_PATH) as conn:
            rows = conn.execute(
                "SELECT url FROM websites"
            ).fetchall()

        urls = [row[0] for row in rows]

        if not urls:
            messagebox.showwarning(
                "No Websites",
                "Add a website first."
            )
            return

        self.start_checks(urls)

    # ---------------- BACKGROUND CHECK ----------------

    def start_checks(self, urls):

        self.busy = True
        self.status_label.config(
            text="Monitoring in progress..."
        )

        thread = threading.Thread(
            target=self.run_checks,
            args=(urls,),
            daemon=True
        )
        thread.start()

    def run_checks(self, urls):

        for url in urls:
            try:
                result = self.inspect_website(url)

                self.root.after(
                    0,
                    lambda u=url, r=result:
                    self.show_result(u, r)
                )

            except Exception as error:

                self.root.after(
                    0,
                    lambda u=url, e=str(error):
                    self.show_result(
                        u,
                        {
                            "status": None,
                            "hash": None,
                            "result": "ERROR: " + e
                        }
                    )
                )

        self.root.after(
            0,
            self.finish_checks
        )

    # ---------------- INSPECT WEBSITE ----------------

    def inspect_website(self, url):

        # Only monitor websites you own or are authorized to inspect.
        # Redirects are deliberately not followed.

        response = requests.get(
            url,
            timeout=12,
            allow_redirects=False,
            stream=True,
            headers={
                "User-Agent": "Authorized-Cyber-Monitor/1.0"
            }
        )

        try:
            content = b""

            for chunk in response.iter_content(8192):
                if not chunk:
                    continue

                remaining = MAX_BYTES - len(content)

                if remaining <= 0:
                    break

                content += chunk[:remaining]

                if len(content) >= MAX_BYTES:
                    break

            status = response.status_code

            content_hash = hashlib.sha256(
                content
            ).hexdigest()

        finally:
            response.close()

        with sqlite3.connect(DB_PATH) as conn:

            old = conn.execute("""
                SELECT last_hash
                FROM websites
                WHERE url = ?
            """, (url,)).fetchone()

            old_hash = old[0] if old else None

            if not old_hash:
                result = "BASELINE CREATED"

            elif old_hash == content_hash:
                result = "NO CHANGE"

            else:
                result = "CONTENT CHANGED"

            timestamp = datetime.now(
                timezone.utc
            ).isoformat()

            conn.execute("""
                UPDATE websites
                SET last_hash = ?,
                    last_status = ?,
                    last_checked = ?
                WHERE url = ?
            """, (
                content_hash,
                status,
                timestamp,
                url
            ))

            conn.execute("""
                INSERT INTO history
                (url, status, content_hash, result, checked_at)
                VALUES (?, ?, ?, ?, ?)
            """, (
                url,
                status,
                content_hash,
                result,
                timestamp
            ))

        return {
            "status": status,
            "hash": content_hash,
            "result": result
        }

    # ---------------- DISPLAY RESULT ----------------

    def show_result(self, url, result):

        status = result["status"]
        label = result["result"]

        message = (
            f"{url}\n"
            f"HTTP Status: {status}\n"
            f"Result: {label}"
        )

        self.status_label.config(
            text=message
        )

        self.load_websites()

        if label == "CONTENT CHANGED":
            messagebox.showwarning(
                "Website Change Detected",
                message
            )

    def finish_checks(self):

        self.busy = False

        self.status_label.config(
            text="Monitoring completed."
        )


# ---------------- START ----------------

if __name__ == "__main__":

    initialize_database()

    root = tk.Tk()

    app = WebsiteMonitor(root)

    root.mainloop()
