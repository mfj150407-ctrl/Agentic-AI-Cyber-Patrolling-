import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import hashlib
import os
import json
import uuid
from datetime import datetime, timezone

# ---------------- CONFIGURATION ----------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EVIDENCE_DIR = os.path.join(BASE_DIR, "evidence")
DB_PATH = os.path.join(BASE_DIR, "evidence.db")

os.makedirs(EVIDENCE_DIR, exist_ok=True)


# ---------------- DATABASE ----------------

def connect_db():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS evidence (
                evidence_id TEXT PRIMARY KEY,
                case_reference TEXT,
                evidence_type TEXT,
                filename TEXT,
                file_path TEXT,
                sha256 TEXT,
                timestamp_utc TEXT,
                notes TEXT
            )
        """)


# ---------------- HASH FUNCTION ----------------

def calculate_hash(file_path):
    sha = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha.update(chunk)

    return sha.hexdigest()


# ---------------- APPLICATION ----------------

class EvidenceManager:

    def __init__(self, root):
        self.root = root
        self.root.title("AGENTIC AI - EVIDENCE MANAGEMENT")
        self.root.geometry("1050x700")
        self.root.configure(bg="#101820")

        self.selected_file = None

        self.build_interface()
        self.load_records()

    def build_interface(self):

        title = tk.Label(
            self.root,
            text="DIGITAL EVIDENCE MANAGEMENT",
            font=("Arial", 21, "bold"),
            bg="#101820",
            fg="#00E5FF"
        )
        title.pack(pady=15)

        form = tk.Frame(self.root, bg="#182630", padx=15, pady=15)
        form.pack(fill="x", padx=20)

        tk.Label(
            form, text="Case Reference:",
            bg="#182630", fg="white"
        ).grid(row=0, column=0, sticky="w", pady=5)

        self.case_entry = tk.Entry(form, width=35)
        self.case_entry.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(
            form, text="Evidence Type:",
            bg="#182630", fg="white"
        ).grid(row=1, column=0, sticky="w", pady=5)

        self.type_combo = ttk.Combobox(
            form,
            values=[
                "Investigation Report",
                "Screenshot",
                "Document",
                "Website Evidence",
                "Other"
            ],
            state="readonly",
            width=32
        )
        self.type_combo.current(0)
        self.type_combo.grid(row=1, column=1, padx=10, pady=5)

        tk.Label(
            form, text="Notes:",
            bg="#182630", fg="white"
        ).grid(row=2, column=0, sticky="nw", pady=5)

        self.notes_entry = tk.Text(form, width=45, height=4)
        self.notes_entry.grid(row=2, column=1, padx=10, pady=5)

        tk.Button(
            form,
            text="SELECT EVIDENCE FILE",
            command=self.select_file,
            bg="#007C91",
            fg="white",
            width=25
        ).grid(row=3, column=0, pady=10)

        self.file_label = tk.Label(
            form,
            text="No file selected",
            bg="#182630",
            fg="#FFD166"
        )
        self.file_label.grid(row=3, column=1, sticky="w")

        tk.Button(
            form,
            text="SAVE EVIDENCE",
            command=self.save_evidence,
            bg="#168A55",
            fg="white",
            width=25
        ).grid(row=4, column=0, pady=10)

        tk.Button(
            form,
            text="VERIFY SELECTED RECORD",
            command=self.verify_selected,
            bg="#B56B00",
            fg="white",
            width=25
        ).grid(row=4, column=1, sticky="w", padx=10)

        # Evidence table

        table_frame = tk.Frame(self.root, bg="#101820")
        table_frame.pack(fill="both", expand=True, padx=20, pady=15)

        columns = (
            "ID", "Case", "Type",
            "Filename", "SHA256", "Timestamp"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for col in columns:
            self.table.heading(col, text=col)
            self.table.column(col, width=150)

        self.table.column("ID", width=110)
        self.table.column("Filename", width=170)
        self.table.column("SHA256", width=220)

        self.table.pack(fill="both", expand=True)

        buttons = tk.Frame(self.root, bg="#101820")
        buttons.pack(pady=10)

        tk.Button(
            buttons,
            text="REFRESH RECORDS",
            command=self.load_records,
            bg="#007C91",
            fg="white",
            width=20
        ).pack(side="left", padx=8)

        tk.Button(
            buttons,
            text="EXPORT JSON MANIFEST",
            command=self.export_manifest,
            bg="#5B4B9A",
            fg="white",
            width=22
        ).pack(side="left", padx=8)

    # ---------------- SELECT FILE ----------------

    def select_file(self):

        path = filedialog.askopenfilename()

        if path:
            self.selected_file = path
            self.file_label.config(
                text=os.path.basename(path)
            )

    # ---------------- SAVE EVIDENCE ----------------

    def save_evidence(self):

        if not self.selected_file:
            messagebox.showwarning(
                "Missing File",
                "Please select an evidence file."
            )
            return

        case = self.case_entry.get().strip()

        if not case:
            messagebox.showwarning(
                "Missing Case",
                "Enter a case reference."
            )
            return

        evidence_id = str(uuid.uuid4())
        timestamp = datetime.now(timezone.utc).isoformat()

        original_name = os.path.basename(self.selected_file)

        destination_name = evidence_id + "_" + original_name
        destination = os.path.join(
            EVIDENCE_DIR,
            destination_name
        )

        try:
            # Copy evidence into the project evidence folder.
            import shutil
            shutil.copy2(self.selected_file, destination)

            file_hash = calculate_hash(destination)

            evidence_type = self.type_combo.get()
            notes = self.notes_entry.get("1.0", "end").strip()

            with connect_db() as conn:
                conn.execute("""
                    INSERT INTO evidence VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    evidence_id,
                    case,
                    evidence_type,
                    original_name,
                    destination,
                    file_hash,
                    timestamp,
                    notes
                ))

            messagebox.showinfo(
                "Evidence Saved",
                f"Evidence saved successfully!\n\n"
                f"Evidence ID:\n{evidence_id}\n\n"
                f"SHA-256:\n{file_hash}"
            )

            self.selected_file = None
            self.file_label.config(text="No file selected")
            self.load_records()

        except Exception as error:
            messagebox.showerror(
                "Save Error",
                str(error)
            )

    # ---------------- LOAD RECORDS ----------------

    def load_records(self):

        for item in self.table.get_children():
            self.table.delete(item)

        with connect_db() as conn:
            records = conn.execute("""
                SELECT evidence_id, case_reference,
                evidence_type, filename, sha256,
                timestamp_utc
                FROM evidence
                ORDER BY timestamp_utc DESC
            """).fetchall()

        for record in records:
            self.table.insert("", "end", values=(
                record[0][:8],
                record[1],
                record[2],
                record[3],
                record[4][:20] + "...",
                record[5]
            ))

    # ---------------- VERIFY EVIDENCE ----------------

    def verify_selected(self):

        selection = self.table.selection()

        if not selection:
            messagebox.showwarning(
                "Select Record",
                "Select an evidence record first."
            )
            return

        short_id = self.table.item(
            selection[0], "values"
        )[0]

        with connect_db() as conn:
            record = conn.execute("""
                SELECT evidence_id, file_path, sha256
                FROM evidence
                WHERE evidence_id LIKE ?
            """, (short_id + "%",)).fetchone()

        if not record:
            messagebox.showerror(
                "Not Found",
                "Evidence record not found."
            )
            return

        evidence_id, path, original_hash = record

        if not os.path.exists(path):
            messagebox.showerror(
                "Evidence Missing",
                "The stored evidence file is missing."
            )
            return

        current_hash = calculate_hash(path)

        if current_hash == original_hash:
            messagebox.showinfo(
                "Integrity Verified",
                "SHA-256 hashes match.\n"
                "No change detected since registration."
            )
        else:
            messagebox.showerror(
                "Integrity Warning",
                "SHA-256 hashes do not match!\n"
                "The file may have been modified."
            )

    # ---------------- EXPORT MANIFEST ----------------

    def export_manifest(self):

        output = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json")]
        )

        if not output:
            return

        with connect_db() as conn:
            rows = conn.execute("""
                SELECT * FROM evidence
                ORDER BY timestamp_utc DESC
            """).fetchall()

            columns = [
                description[0]
                for description in conn.execute(
                    "SELECT * FROM evidence LIMIT 0"
                ).description
            ]

        manifest = [
            dict(zip(columns, row))
            for row in rows
        ]

        with open(output, "w", encoding="utf-8") as file:
            json.dump(manifest, file, indent=4)

        messagebox.showinfo(
            "Export Complete",
            "Evidence manifest exported successfully."
        )


# ---------------- START APPLICATION ----------------

if __name__ == "__main__":
    initialize_database()

    root = tk.Tk()
    app = EvidenceManager(root)
    root.mainloop()
