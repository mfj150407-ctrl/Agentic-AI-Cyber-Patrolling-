import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import re
import os
import json

from pypdf import PdfReader
from docx import Document


# ==========================================
# CYBER INDICATOR EXTRACTION
# ==========================================

def extract_indicators(text):

    if not text:
        return []

    text = str(text)

    patterns = {
        "URL": r'https?://[^\s<>"\']+|www\.[^\s<>"\']+',

        "EMAIL": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',

        "PHONE": r'(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)',

        "TELEGRAM": r'(?:https?://)?t\.me/[A-Za-z0-9_]+',

        "INSTAGRAM": r'(?:https?://)?(?:www\.)?instagram\.com/[A-Za-z0-9_.]+',

        "FACEBOOK": r'(?:https?://)?(?:www\.)?facebook\.com/[A-Za-z0-9./_-]+',

        "WHATSAPP": r'(?:https?://)?(?:wa\.me/|chat\.whatsapp\.com/)[A-Za-z0-9]+',

        "UPI": r'\b[a-zA-Z0-9._-]+@(ybl|paytm|okaxis|okicici|oksbi|ibl|axl)\b'
    }

    results = []

    for category, pattern in patterns.items():

        matches = re.findall(
            pattern,
            text,
            re.IGNORECASE
        )

        if category == "UPI":
            matches = re.finditer(
                pattern,
                text,
                re.IGNORECASE
            )

            values = [match.group() for match in matches]

        else:

            matches = re.findall(
                pattern,
                text,
                re.IGNORECASE
            )

            values = matches

        for value in values:

            value = value.rstrip(".,;:!?)")

            results.append((category, value))

    return list(set(results))


# ==========================================
# DOCUMENT TEXT EXTRACTION
# ==========================================

def extract_pdf(path):

    reader = PdfReader(path)

    text = ""

    for page in reader.pages:

        text += page.extract_text() or ""

        text += "\n"

    return text


def extract_word(path):

    document = Document(path)

    text = ""

    for paragraph in document.paragraphs:

        text += paragraph.text + "\n"

    for table in document.tables:

        for row in table.rows:

            text += " ".join(
                cell.text for cell in row.cells
            ) + "\n"

    return text


def extract_json(path):

    with open(path, "r", encoding="utf-8") as file:

        data = json.load(file)

    return json.dumps(
        data,
        ensure_ascii=False,
        indent=2
    )


# ==========================================
# SPREADSHEET PROCESSING
# ==========================================

def process_spreadsheet(path):

    records = []

    if path.lower().endswith(".csv"):

        try:

            df = pd.read_csv(
                path,
                dtype=str,
                encoding="utf-8-sig"
            )

        except UnicodeDecodeError:

            df = pd.read_csv(
                path,
                dtype=str,
                encoding="cp1252"
            )

    else:

        sheets = pd.read_excel(
            path,
            sheet_name=None,
            dtype=str
        )

        df = pd.concat(
            sheets.values(),
            ignore_index=True
        )

    df.columns = [
        str(column).strip()
        for column in df.columns
    ]

    target_columns = []

    for column in df.columns:

        normalized = re.sub(
            r'[^a-z0-9]',
            '',
            column.lower()
        )

        if (
            "crimeadditionalinformation" in normalized
            or "suspectdetails" in normalized
        ):

            target_columns.append(column)

    if not target_columns:

        raise ValueError(
            "Required complaint columns not found."
        )

    for index, row in df.iterrows():

        complaint_id = row.get(
            "Complaint ID",
            index + 1
        )

        for column in target_columns:

            records.append((
                str(complaint_id),
                str(row[column]),
                column
            ))

    return records


# ==========================================
# UNIVERSAL FILE PROCESSOR
# ==========================================

def process_file(path):

    extension = os.path.splitext(path)[1].lower()

    records = []

    if extension in [".xlsx", ".csv"]:

        records = process_spreadsheet(path)

    elif extension == ".pdf":

        records.append((
            "PDF DOCUMENT",
            extract_pdf(path),
            "PDF CONTENT"
        ))

    elif extension == ".docx":

        records.append((
            "WORD DOCUMENT",
            extract_word(path),
            "WORD CONTENT"
        ))

    elif extension == ".json":

        records.append((
            "JSON DOCUMENT",
            extract_json(path),
            "JSON CONTENT"
        ))

    else:

        raise ValueError(
            "Unsupported file format."
        )

    return records


# ==========================================
# BATCH FILE UPLOAD
# ==========================================

def upload_files():

    paths = filedialog.askopenfilenames(

        title="Select Complaint Documents",

        filetypes=[
            ("Supported Files",
             "*.xlsx *.csv *.pdf *.docx *.json"),

            ("All Files", "*.*")
        ]

    )

    if not paths:
        return

    for item in table.get_children():

        table.delete(item)

    total = 0

    successful = 0

    failed = []

    for path in paths:

        filename = os.path.basename(path)

        try:

            records = process_file(path)

            successful += 1

            for complaint_id, text, source in records:

                indicators = extract_indicators(text)

                for category, value in indicators:

                    table.insert(
                        "",
                        "end",
                        values=(
                            filename,
                            complaint_id,
                            category,
                            value,
                            source
                        )
                    )

                    total += 1

        except Exception as error:

            failed.append(
                filename + ": " + str(error)
            )

    status_label.config(

        text=(
            "Files: {} | Successful: {} | "
            "Failed: {} | Indicators: {}"
        ).format(
            len(paths),
            successful,
            len(failed),
            total
        )

    )

    message = (
        "Processing completed!\n\n"
        "Files selected: {}\n"
        "Successful: {}\n"
        "Failed: {}\n"
        "Indicators extracted: {}"
    ).format(
        len(paths),
        successful,
        len(failed),
        total
    )

    if failed:

        message += "\n\nErrors:\n" + "\n".join(failed[:5])

    messagebox.showinfo(
        "Intelligence Processing",
        message
    )


# ==========================================
# GRAPHICAL INTERFACE
# ==========================================

root = tk.Tk()

root.title(
    "AGENTIC AI - MULTI FORMAT INTELLIGENCE"
)

root.geometry("1200x700")

root.configure(
    bg="#101820"
)


# Heading

tk.Label(

    root,

    text="AGENTIC AI",

    font=("Arial", 28, "bold"),

    fg="#00FFAA",

    bg="#101820"

).pack(pady=10)


tk.Label(

    root,

    text="MULTI-FORMAT CYBER INTELLIGENCE ENGINE",

    font=("Arial", 15),

    fg="white",

    bg="#101820"

).pack(pady=5)


# Upload Button

tk.Button(

    root,

    text="UPLOAD MULTIPLE COMPLAINT FILES",

    font=("Arial", 13, "bold"),

    bg="#00FFAA",

    fg="black",

    command=upload_files

).pack(pady=20)


# Status

status_label = tk.Label(

    root,

    text="Waiting for documents...",

    font=("Arial", 12),

    fg="white",

    bg="#101820"

)

status_label.pack(pady=10)


# Results Table

frame = tk.Frame(root)

frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=15
)


columns = (

    "File Name",

    "Complaint ID",

    "Indicator Type",

    "Extracted Indicator",

    "Source Field"

)


table = ttk.Treeview(

    frame,

    columns=columns,

    show="headings"

)


for column in columns:

    table.heading(
        column,
        text=column
    )

    table.column(
        column,
        width=220
    )


scrollbar = ttk.Scrollbar(

    frame,

    orient="vertical",

    command=table.yview

)

table.configure(
    yscrollcommand=scrollbar.set
)


table.pack(
    side="left",
    fill="both",
    expand=True
)

scrollbar.pack(
    side="right",
    fill="y"
)


# Footer

tk.Label(

    root,

    text="CYBER CRIME INTELLIGENCE | VERSION 2.0",

    font=("Arial", 9),

    fg="gray",

    bg="#101820"

).pack(pady=10)


root.mainloop()
