import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter.scrolledtext import ScrolledText

import sqlite3
import csv
import re
import os
import threading


DATABASE = "cyber_intelligence.db"


# =====================================
# DATABASE INITIALIZATION
# =====================================

def initialize_database():

    connection = sqlite3.connect(DATABASE)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS intelligence (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            indicator TEXT NOT NULL,

            indicator_type TEXT NOT NULL,

            status TEXT NOT NULL,

            source TEXT,

            remarks TEXT,

            date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            UNIQUE(indicator, indicator_type, source)
        )
    """)

    connection.commit()

    connection.close()


# =====================================
# NORMALIZATION
# =====================================

def normalize_indicator(value, indicator_type):

    value = value.strip()

    if indicator_type == "Domain":

        value = value.lower().rstrip(".")

    elif indicator_type == "URL":

        value = value.lower().rstrip("/")

    elif indicator_type in ["Email", "UPI ID"]:

        value = value.lower()

    elif indicator_type == "Phone":

        value = re.sub(r"\D", "", value)

    return value


# =====================================
# ADD INTELLIGENCE RECORD
# =====================================

def add_record(indicator, indicator_type, status, source, remarks):

    indicator = normalize_indicator(
        indicator,
        indicator_type
    )

    connection = sqlite3.connect(DATABASE)

    cursor = connection.cursor()

    try:

        cursor.execute("""
            INSERT INTO intelligence
            (indicator, indicator_type, status, source, remarks)

            VALUES (?, ?, ?, ?, ?)
        """, (
            indicator,
            indicator_type,
            status,
            source,
            remarks
        ))

        connection.commit()

        return "Record added successfully."

    except sqlite3.IntegrityError:

        return "This indicator already exists for that source."

    finally:

        connection.close()


# =====================================
# EXTRACT INDICATORS
# =====================================

def extract_indicators(text):

    results = []

    patterns = {

        "URL":
            r'https?://[^\s<>"\']+',

        "Email":
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',

        "Phone":
            r'(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)',

        "UPI ID":
            r'\b[A-Za-z0-9._-]+@[A-Za-z][A-Za-z0-9.-]*\b'

    }

    for indicator_type, pattern in patterns.items():

        matches = re.findall(
            pattern,
            text,
            re.IGNORECASE
        )

        for value in matches:

            results.append((
                value,
                indicator_type
            ))

    # Extract domains from URLs.
    urls = re.findall(
        patterns["URL"],
        text,
        re.IGNORECASE
    )

    for url in urls:

        domain_match = re.search(
            r'https?://([^/:?#]+)',
            url,
            re.IGNORECASE
        )

        if domain_match:

            results.append((
                domain_match.group(1),
                "Domain"
            ))

    # Remove duplicates.
    unique_results = list(dict.fromkeys(results))

    return unique_results


# =====================================
# CORRELATION ENGINE
# =====================================

def search_indicator(indicator, indicator_type):

    indicator = normalize_indicator(
        indicator,
        indicator_type
    )

    connection = sqlite3.connect(DATABASE)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT indicator, indicator_type,
               status, source, remarks, date_added

        FROM intelligence

        WHERE indicator = ?
        AND indicator_type = ?
    """, (
        indicator,
        indicator_type
    ))

    records = cursor.fetchall()

    connection.close()

    return records


def correlate_complaint(text):

    indicators = extract_indicators(text)

    report = []

    report.append("THREAT INTELLIGENCE CORRELATION REPORT")
    report.append("=" * 65)

    report.append(
        "\nTotal extracted indicators: "
        + str(len(indicators))
    )

    matched_count = 0

    for indicator, indicator_type in indicators:

        records = search_indicator(
            indicator,
            indicator_type
        )

        report.append(
            "\n\nIndicator: " + indicator
        )

        report.append(
            "Type: " + indicator_type
        )

        if records:

            matched_count += 1

            for record in records:

                report.append(
                    "Status: " + record[2]
                )

                report.append(
                    "Source: " + str(record[3])
                )

                report.append(
                    "Remarks: " + str(record[4])
                )

                report.append(
                    "Date added: " + str(record[5])
                )

        else:

            report.append(
                "Status: NOT FOUND IN LOCAL DATABASE"
            )

    report.append(
        "\n\nTOTAL MATCHES: " + str(matched_count)
    )

    report.append(
        "\nImportant: Not found does not mean safe."
    )

    report.append(
        "\nA database match is not proof of wrongdoing."
    )

    report.append(
        "\nAll results require source verification and human review."
    )

    return "\n".join(report)


# =====================================
# CSV IMPORT
# =====================================

def import_csv():

    filepath = filedialog.askopenfilename(

        title="Import Intelligence CSV",

        filetypes=[
            ("CSV Files", "*.csv")
        ]
    )

    if not filepath:
        return

    imported = 0
    skipped = 0

    try:

        with open(
            filepath,
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            required = {
                "indicator",
                "indicator_type",
                "status",
                "source",
                "remarks"
            }

            if not required.issubset(
                set(reader.fieldnames or [])
            ):

                raise ValueError(
                    "CSV must contain these columns: "
                    "indicator, indicator_type, status, source, remarks"
                )

            for row in reader:

                result = add_record(

                    row["indicator"],

                    row["indicator_type"],

                    row["status"],

                    row["source"],

                    row["remarks"]

                )

                if result == "Record added successfully.":
                    imported += 1

                else:
                    skipped += 1

        refresh_records()

        messagebox.showinfo(
            "CSV Import",
            f"Imported: {imported}\nSkipped: {skipped}"
        )

    except Exception as error:

        messagebox.showerror(
            "Import Error",
            str(error)
        )


# =====================================
# ADD RECORD BUTTON
# =====================================

def add_intelligence_record():

    indicator = indicator_entry.get().strip()

    indicator_type = type_combo.get()

    status = status_combo.get()

    source = source_entry.get().strip()

    remarks = remarks_entry.get().strip()

    if not indicator or not source:

        messagebox.showwarning(
            "Missing Information",
            "Enter an indicator and its source."
        )

        return

    result = add_record(
        indicator,
        indicator_type,
        status,
        source,
        remarks
    )

    messagebox.showinfo(
        "Database",
        result
    )

    refresh_records()


# =====================================
# REFRESH DATABASE TABLE
# =====================================

def refresh_records():

    for item in table.get_children():

        table.delete(item)

    connection = sqlite3.connect(DATABASE)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT indicator, indicator_type,
               status, source, date_added

        FROM intelligence

        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    connection.close()

    for record in records:

        table.insert(
            "",
            tk.END,
            values=record
        )


# =====================================
# RUN CORRELATION
# =====================================

def start_correlation():

    complaint = complaint_box.get(
        "1.0",
        tk.END
    ).strip()

    if not complaint:

        messagebox.showwarning(
            "Missing Complaint",
            "Enter complaint information."
        )

        return

    correlate_button.config(
        state="disabled"
    )

    status_label.config(
        text="Checking local intelligence database..."
    )

    threading.Thread(
        target=run_correlation,
        args=(complaint,),
        daemon=True
    ).start()


def run_correlation(complaint):

    try:

        report = correlate_complaint(complaint)

        root.after(
            0,
            display_report,
            report
        )

    except Exception as error:

        root.after(
            0,
            show_error,
            str(error)
        )


# =====================================
# REPORT DISPLAY
# =====================================

def display_report(report):

    report_window = tk.Toplevel(root)

    report_window.title(
        "Threat Intelligence Report"
    )

    report_window.geometry("850x650")

    output = ScrolledText(
        report_window,
        font=("Consolas", 10),
        wrap="word"
    )

    output.pack(
        fill="both",
        expand=True
    )

    output.insert(
        tk.END,
        report
    )

    output.config(
        state="disabled"
    )

    correlate_button.config(
        state="normal"
    )

    status_label.config(
        text="Correlation completed."
    )


def show_error(error):

    correlate_button.config(
        state="normal"
    )

    status_label.config(
        text="Correlation failed."
    )

    messagebox.showerror(
        "Error",
        str(error)
    )


# =====================================
# MAIN APPLICATION
# =====================================

initialize_database()

root = tk.Tk()

root.title(
    "AGENTIC AI - THREAT INTELLIGENCE"
)

root.geometry("1150x850")

root.configure(
    bg="#101820"
)


heading = tk.Label(
    root,
    text="THREAT INTELLIGENCE ENGINE",
    font=("Arial", 22, "bold"),
    bg="#101820",
    fg="#00E5FF"
)

heading.pack(pady=15)


# ADD RECORD SECTION

add_frame = tk.LabelFrame(
    root,
    text="Add Local Intelligence Record",
    bg="#18232E",
    fg="white",
    padx=10,
    pady=10
)

add_frame.pack(
    fill="x",
    padx=15,
    pady=10
)


indicator_entry = tk.Entry(
    add_frame,
    width=25
)

indicator_entry.grid(
    row=0,
    column=0,
    padx=5,
    pady=5
)


type_combo = ttk.Combobox(
    add_frame,
    values=[
        "Domain",
        "URL",
        "UPI ID",
        "Email",
        "Phone"
    ],
    state="readonly",
    width=15
)

type_combo.set("Domain")

type_combo.grid(
    row=0,
    column=1,
    padx=5
)


status_combo = ttk.Combobox(
    add_frame,
    values=[
        "Confirmed blacklist",
        "Reported",
        "Suspected",
        "Verified benign",
        "Unknown"
    ],
    state="readonly",
    width=20
)

status_combo.set("Reported")

status_combo.grid(
    row=0,
    column=2,
    padx=5
)


source_entry = tk.Entry(
    add_frame,
    width=20
)

source_entry.insert(
    0,
    "Test intelligence source"
)

source_entry.grid(
    row=1,
    column=0,
    padx=5,
    pady=5
)


remarks_entry = tk.Entry(
    add_frame,
    width=40
)

remarks_entry.insert(
    0,
    "Synthetic test record"
)

remarks_entry.grid(
    row=1,
    column=1,
    columnspan=2,
    padx=5
)


add_button = tk.Button(
    add_frame,
    text="ADD RECORD",
    command=add_intelligence_record,
    bg="#007C91",
    fg="white"
)

add_button.grid(
    row=0,
    column=3,
    rowspan=2,
    padx=10
)


# CSV IMPORT

import_button = tk.Button(
    root,
    text="IMPORT INTELLIGENCE CSV",
    command=import_csv,
    bg="#007C91",
    fg="white"
)

import_button.pack(pady=8)


# DATABASE TABLE

table = ttk.Treeview(
    root,
    columns=(
        "Indicator",
        "Type",
        "Status",
        "Source",
        "Date"
    ),
    show="headings",
    height=8
)

for column in (
    "Indicator",
    "Type",
    "Status",
    "Source",
    "Date"
):

    table.heading(
        column,
        text=column
    )

    table.column(
        column,
        width=190
    )

table.pack(
    fill="both",
    padx=15,
    pady=10
)


# COMPLAINT CORRELATION

complaint_box = ScrolledText(
    root,
    height=8,
    font=("Arial", 10)
)

complaint_box.pack(
    fill="both",
    padx=15,
    pady=10
)


correlate_button = tk.Button(
    root,
    text="CORRELATE COMPLAINT",
    command=start_correlation,
    bg="#00A878",
    fg="white",
    font=("Arial", 12, "bold"),
    padx=20,
    pady=10
)

correlate_button.pack(pady=10)


status_label = tk.Label(
    root,
    text="LOCAL THREAT INTELLIGENCE READY",
    bg="#101820",
    fg="#00E676"
)

status_label.pack(pady=10)


refresh_records()

root.mainloop()
