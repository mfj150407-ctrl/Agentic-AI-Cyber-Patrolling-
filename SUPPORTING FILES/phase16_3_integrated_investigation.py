import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter.scrolledtext import ScrolledText

import sqlite3
import hashlib
import re
import json
import shutil

from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlparse


BASE_DIR = Path(__file__).resolve().parent
INTEL_DB = BASE_DIR / "cyber_intelligence.db"


def extract_indicators(text):

    results = {
        "URLs": [],
        "Domains": [],
        "Emails": [],
        "Phone Numbers": [],
        "UPI IDs": []
    }

    results["URLs"] = list(set(re.findall(
        r'https?://[^\s<>"\']+',
        text,
        re.IGNORECASE
    )))

    results["Emails"] = list(set(re.findall(
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',
        text
    )))

    results["Phone Numbers"] = list(set(re.findall(
        r'(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)',
        text
    )))

    # Avoid classifying ordinary email addresses as UPI IDs
    upi_candidates = re.findall(
        r'\b[A-Za-z0-9._-]+@[A-Za-z0-9]+\b',
        text
    )

    results["UPI IDs"] = list(set(
        item for item in upi_candidates
        if item.lower() not in [
            email.lower() for email in results["Emails"]
        ]
    ))

    for url in results["URLs"]:

        try:
            domain = urlparse(url).hostname

            if domain:
                results["Domains"].append(domain.lower())

        except Exception:
            pass

    results["Domains"] = list(set(results["Domains"]))

    return results


def correlate_indicators(indicators):

    matches = []

    if not INTEL_DB.exists():

        return {
            "database_status": "Database not found",
            "matches": []
        }

    try:

        connection = sqlite3.connect(str(INTEL_DB))
        cursor = connection.cursor()

        cursor.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name='intelligence'"
        )

        if not cursor.fetchone():

            connection.close()

            return {
                "database_status": "Intelligence table not found",
                "matches": []
            }

        indicator_types = {
            "URLs": "URL",
            "Domains": "Domain",
            "Emails": "Email",
            "Phone Numbers": "Phone",
            "UPI IDs": "UPI ID"
        }

        for category, values in indicators.items():

            indicator_type = indicator_types[category]

            for value in values:

                cursor.execute(
                    """
                    SELECT indicator, indicator_type,
                           status, source, remarks
                    FROM intelligence
                    WHERE LOWER(indicator) = LOWER(?)
                    AND indicator_type = ?
                    """,
                    (value, indicator_type)
                )

                for row in cursor.fetchall():

                    matches.append({
                        "indicator": row[0],
                        "type": row[1],
                        "status": row[2],
                        "source": row[3],
                        "remarks": row[4]
                    })

        connection.close()

        return {
            "database_status": "Connected successfully",
            "matches": matches
        }

    except Exception as error:

        return {
            "database_status": "Error: " + str(error),
            "matches": []
        }


def run_investigation():

    path = filedialog.askopenfilename(
        title="Select Synthetic Complaint",
        filetypes=[("Text Files", "*.txt")]
    )

    if not path:
        return

    try:

        complaint_path = Path(path)

        complaint = complaint_path.read_text(
            encoding="utf-8"
        )

        # Extract indicators
        indicators = extract_indicators(complaint)

        # Local intelligence correlation
        correlation = correlate_indicators(indicators)

        # Evidence hashing
        file_hash = hashlib.sha256(
            complaint_path.read_bytes()
        ).hexdigest()

        timestamp = datetime.now(
            timezone.utc
        ).isoformat()

        # Create demonstration evidence folder
        evidence_folder = BASE_DIR / "phase16_demo_evidence"

        evidence_folder.mkdir(exist_ok=True)

        case_reference = (
            "DEMO-" +
            datetime.now().strftime("%Y%m%d_%H%M%S")
        )

        evidence_copy = evidence_folder / (
            case_reference + "_complaint.txt"
        )

        shutil.copy2(complaint_path, evidence_copy)

        # Verify copied evidence
        copied_hash = hashlib.sha256(
            evidence_copy.read_bytes()
        ).hexdigest()

        integrity_verified = file_hash == copied_hash

        # Build consolidated report
        report = {
            "case_reference": case_reference,
            "generated_utc": timestamp,
            "classification": "SYNTHETIC DEMONSTRATION",
            "complaint_file": complaint_path.name,
            "extracted_indicators": indicators,
            "threat_intelligence": correlation,
            "evidence": {
                "stored_file": str(evidence_copy),
                "original_sha256": file_hash,
                "copied_sha256": copied_hash,
                "integrity_verified": integrity_verified
            },
            "important_note": (
                "Local database matches are indicators only. "
                "No match does not establish that an indicator "
                "is safe. Human verification is required."
            )
        }

        report_path = evidence_folder / (
            case_reference + "_investigation_report.json"
        )

        with open(
            report_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                report,
                file,
                indent=4
            )

        # Display report
        output_box.delete("1.0", tk.END)

        output_box.insert(
            tk.END,
            "INTEGRATED INVESTIGATION COMPLETED\n"
        )

        output_box.insert(
            tk.END,
            "=" * 55 + "\n\n"
        )

        output_box.insert(
            tk.END,
            f"Case Reference: {case_reference}\n\n"
        )

        for category, values in indicators.items():

            output_box.insert(
                tk.END,
                f"{category}:\n"
            )

            if values:

                for value in values:

                    output_box.insert(
                        tk.END,
                        f"  - {value}\n"
                    )

            else:

                output_box.insert(
                    tk.END,
                    "  No indicators extracted\n"
                )

            output_box.insert(tk.END, "\n")

        output_box.insert(
            tk.END,
            "THREAT INTELLIGENCE CORRELATION\n"
        )

        output_box.insert(
            tk.END,
            f"Database: {correlation['database_status']}\n"
        )

        if correlation["matches"]:

            for match in correlation["matches"]:

                output_box.insert(
                    tk.END,
                    f"\nIndicator: {match['indicator']}\n"
                    f"Type: {match['type']}\n"
                    f"Status: {match['status']}\n"
                    f"Source: {match['source']}\n"
                )

        else:

            output_box.insert(
                tk.END,
                "\nNo exact local database matches found.\n"
            )

        output_box.insert(
            tk.END,
            "\nEVIDENCE INTEGRITY\n"
        )

        output_box.insert(
            tk.END,
            f"SHA-256: {file_hash}\n"
        )

        output_box.insert(
            tk.END,
            f"Copy verified: {integrity_verified}\n"
        )

        output_box.insert(
            tk.END,
            f"\nReport saved:\n{report_path}\n"
        )

        output_box.insert(
            tk.END,
            "\nThis is a synthetic demonstration. "
            "Human review is mandatory."
        )

        messagebox.showinfo(
            "Investigation Complete",
            "Integrated investigation completed!\n\n"
            f"Case: {case_reference}\n\n"
            f"Report:\n{report_path}"
        )

    except Exception as error:

        messagebox.showerror(
            "Investigation Error",
            str(error)
        )


# GUI

root = tk.Tk()

root.title(
    "PHASE 16.3 - INTEGRATED CYBER INVESTIGATION"
)

root.geometry("950x700")
root.configure(bg="#101820")

title = tk.Label(
    root,
    text="INTEGRATED CYBER INTELLIGENCE SYSTEM",
    font=("Arial", 19, "bold"),
    fg="#00e5ff",
    bg="#101820"
)

title.pack(pady=20)

description = tk.Label(
    root,
    text=(
        "Complaint Extraction | Threat Correlation | "
        "Evidence Integrity | Reporting"
    ),
    font=("Arial", 11),
    fg="white",
    bg="#101820"
)

description.pack(pady=5)

run_button = tk.Button(
    root,
    text="START INTEGRATED INVESTIGATION",
    command=run_investigation,
    font=("Arial", 13, "bold"),
    bg="#007acc",
    fg="white",
    width=35,
    height=2
)

run_button.pack(pady=20)

output_box = ScrolledText(
    root,
    width=110,
    height=27,
    font=("Consolas", 10)
)

output_box.pack(
    padx=15,
    pady=10,
    fill="both",
    expand=True
)

root.mainloop()
