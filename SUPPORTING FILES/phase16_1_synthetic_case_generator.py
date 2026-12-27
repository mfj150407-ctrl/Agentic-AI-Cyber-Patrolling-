import tkinter as tk
from tkinter import messagebox
from pathlib import Path
import csv
from datetime import datetime


def generate_case():

    try:
        # Create a unique case reference
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        case_reference = "DEMO-CYBER-" + timestamp

        # Create output folder beside this Python file
        project_folder = Path(__file__).resolve().parent
        output_folder = project_folder / ("synthetic_case_" + timestamp)

        output_folder.mkdir(parents=True, exist_ok=True)

        # ------------------------------------------------
        # 1. Synthetic complaint
        # ------------------------------------------------

        complaint = """
SYNTHETIC CYBERCRIME COMPLAINT
================================

Case Reference: {case_reference}
Case Type: Demonstration Only
Data Classification: FICTIONAL TEST DATA

COMPLAINT DETAILS:

A fictional individual reports receiving a suspicious
message claiming that a parcel delivery could not be
completed.

The message instructed the recipient to visit:

https://parcel-check.example.invalid/track?id=DEMO-001

The message also displayed the contact address:

support@parcel-check.example.invalid

The complainant became suspicious because the message
created urgency and requested additional information.

A fictional payment reference was mentioned:

DEMO-UPI-0001

No payment was made.

No credentials or personal information were submitted.

INVESTIGATION OBJECTIVES:

1. Extract digital indicators.
2. Identify possible phishing characteristics.
3. Correlate indicators with local threat intelligence.
4. Perform passive domain intelligence checks where
   appropriate.
5. Preserve synthetic evidence.
6. Generate an explainable investigation report.

IMPORTANT:

This is entirely fictional demonstration data.

The example.invalid domain is reserved for testing.
Do not replace it with a real target without proper
authorization.

No real person, organization, payment account or
victim is represented in this complaint.
""".format(case_reference=case_reference)

        complaint_path = output_folder / "sample_complaint.txt"

        with open(complaint_path, "w", encoding="utf-8") as file:
            file.write(complaint.strip())

        # ------------------------------------------------
        # 2. Threat intelligence import CSV
        # ------------------------------------------------

        indicators = [
            {
                "indicator": "parcel-check.example.invalid",
                "indicator_type": "Domain",
                "status": "Reported",
                "source": "Synthetic Demo",
                "remarks": "Fictional parcel phishing domain"
            },
            {
                "indicator": "https://parcel-check.example.invalid/track?id=DEMO-001",
                "indicator_type": "URL",
                "status": "Reported",
                "source": "Synthetic Demo",
                "remarks": "Fictional suspicious tracking URL"
            },
            {
                "indicator": "support@parcel-check.example.invalid",
                "indicator_type": "Email",
                "status": "Suspected",
                "source": "Synthetic Demo",
                "remarks": "Fictional contact email"
            }
        ]

        csv_path = output_folder / "threat_intelligence_import.csv"

        with open(csv_path, "w", newline="", encoding="utf-8") as file:

            fieldnames = [
                "indicator",
                "indicator_type",
                "status",
                "source",
                "remarks"
            ]

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(indicators)

        # ------------------------------------------------
        # 3. Case details
        # ------------------------------------------------

        details = f"""
SYNTHETIC CASE PACKAGE
=====================

Case Reference: {case_reference}

Generated: {datetime.now().isoformat(timespec="seconds")}

Files Created:

1. sample_complaint.txt
2. threat_intelligence_import.csv
3. case_details.txt

Purpose:
End-to-end demonstration of the Agentic AI
Cyber Patrolling and Digital Intelligence system.

All information is fictional.
No real-world investigation was performed.
"""

        details_path = output_folder / "case_details.txt"

        with open(details_path, "w", encoding="utf-8") as file:
            file.write(details.strip())

        messagebox.showinfo(
            "SUCCESS",
            "Synthetic case generated successfully!\n\n"
            f"Case Reference:\n{case_reference}\n\n"
            f"Output Folder:\n{output_folder}\n\n"
            "Three demonstration files have been created."
        )

        status_label.config(
            text="SUCCESS: Synthetic case generated!",
            fg="#00ff99"
        )

    except Exception as error:

        messagebox.showerror(
            "ERROR",
            str(error)
        )


# ----------------------------------------------------
# GUI
# ----------------------------------------------------

root = tk.Tk()

root.title("PHASE 16.1 - SYNTHETIC CASE GENERATOR")
root.geometry("650x430")
root.configure(bg="#101820")

title = tk.Label(
    root,
    text="SYNTHETIC CYBERCRIME CASE GENERATOR",
    font=("Arial", 17, "bold"),
    fg="#00e5ff",
    bg="#101820"
)

title.pack(pady=30)

description = tk.Label(
    root,
    text=(
        "Generate fictional cybercrime complaint data\n"
        "for end-to-end system demonstration."
    ),
    font=("Arial", 12),
    fg="white",
    bg="#101820",
    justify="center"
)

description.pack(pady=15)

generate_button = tk.Button(
    root,
    text="GENERATE DEMO CASE",
    font=("Arial", 14, "bold"),
    bg="#007acc",
    fg="white",
    width=25,
    height=2,
    command=generate_case
)

generate_button.pack(pady=35)

status_label = tk.Label(
    root,
    text="Waiting for your command...",
    font=("Arial", 11),
    fg="yellow",
    bg="#101820"
)

status_label.pack(pady=15)

footer = tk.Label(
    root,
    text="AGENTIC AI - CYBER PATROLLING & DIGITAL INTELLIGENCE",
    font=("Arial", 9),
    fg="gray",
    bg="#101820"
)

footer.pack(side="bottom", pady=15)

root.mainloop()
