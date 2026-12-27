import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import re
from urllib.parse import urlparse

# ---------------------------------
# CYBER INDICATOR EXTRACTION ENGINE
# ---------------------------------

def extract_indicators(text):

    if pd.isna(text):
        return []

    text = str(text)

    indicators = []

    patterns = {
        "URL": r'https?://[^\s<>"\']+|www\.[^\s<>"\']+',

        "EMAIL": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',

        "PHONE": r'(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)',

        "UPI ID": r'\b[a-zA-Z0-9._-]+@[a-zA-Z]{2,}\b',

        "TELEGRAM": r'(?:https?://)?t\.me/[A-Za-z0-9_]+',

        "INSTAGRAM": r'(?:https?://)?(?:www\.)?instagram\.com/[A-Za-z0-9_.]+',

        "FACEBOOK": r'(?:https?://)?(?:www\.)?facebook\.com/[A-Za-z0-9./_-]+',

        "WHATSAPP": r'(?:https?://)?(?:wa\.me/|chat\.whatsapp\.com/)[A-Za-z0-9]+'
    }

    for category, pattern in patterns.items():

        matches = re.findall(pattern, text, re.IGNORECASE)

        for match in matches:

            value = match.rstrip(".,;:!?)")

            indicators.append((category, value))

    # Remove duplicates
    return list(set(indicators))


# ---------------------------------
# FILE PROCESSING
# ---------------------------------

def upload_file():

    file_path = filedialog.askopenfilename(
        filetypes=[
            ("Excel Files", "*.xlsx"),
            ("CSV Files", "*.csv")
        ]
    )

    if not file_path:
        return

    try:

        if file_path.endswith(".csv"):

            try:
                df = pd.read_csv(file_path, dtype=str, encoding="utf-8-sig")
            except UnicodeDecodeError:
                df = pd.read_csv(file_path, dtype=str, encoding="cp1252")

        else:

            df = pd.read_excel(file_path, dtype=str)

        df.columns = [
            str(column).strip() for column in df.columns
        ]

        # Identify relevant columns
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

            messagebox.showwarning(
                "Column Not Found",
                "Could not identify Crime Additional Information "
                "or Suspect Details columns."
            )

            return

        # Clear previous results
        for item in table.get_children():
            table.delete(item)

        total_indicators = 0

        # Process complaints
        for index, row in df.iterrows():

            complaint_id = row.get("Complaint ID", index + 1)

            for column in target_columns:

                indicators = extract_indicators(row[column])

                for category, value in indicators:

                    table.insert(
                        "",
                        "end",
                        values=(
                            complaint_id,
                            category,
                            value,
                            column
                        )
                    )

                    total_indicators += 1

        status_label.config(
            text="Complaints: {} | Indicators: {}".format(
                len(df),
                total_indicators
            )
        )

        messagebox.showinfo(
            "Analysis Completed",
            "Complaint analysis completed successfully!"
        )

    except Exception as error:

        messagebox.showerror(
            "Processing Error",
            str(error)
        )


# ---------------------------------
# GUI DASHBOARD
# ---------------------------------

root = tk.Tk()

root.title("AGENTIC AI - COMPLAINT INTELLIGENCE")

root.geometry("1100x650")

root.configure(bg="#101820")

title = tk.Label(
    root,
    text="NCRP COMPLAINT INTELLIGENCE",
    font=("Arial", 22, "bold"),
    fg="#00FFAA",
    bg="#101820"
)

title.pack(pady=15)


upload_button = tk.Button(
    root,
    text="UPLOAD NCRP EXCEL / CSV",
    font=("Arial", 12, "bold"),
    bg="#00FFAA",
    fg="black",
    command=upload_file
)

upload_button.pack(pady=15)


status_label = tk.Label(
    root,
    text="Waiting for complaint data...",
    font=("Arial", 12),
    fg="white",
    bg="#101820"
)

status_label.pack(pady=10)


# Results Table

frame = tk.Frame(root)

frame.pack(fill="both", expand=True, padx=20, pady=15)

columns = (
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

    table.heading(column, text=column)

    table.column(
        column,
        width=250
    )

table.pack(
    fill="both",
    expand=True
)


root.mainloop()
