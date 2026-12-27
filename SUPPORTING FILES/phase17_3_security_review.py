import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText

from pathlib import Path
from datetime import datetime
import re
import json


BASE_DIR = Path(__file__).resolve().parent

REPORT_DIR = BASE_DIR / "security_reports"

REPORT_DIR.mkdir(exist_ok=True)


# Security patterns to identify potential weaknesses

PATTERNS = {
    "Unsafe eval usage": r"\beval\s*\(",

    "Unsafe exec usage": r"\bexec\s*\(",

    "SSL verification disabled": r"verify\s*=\s*False",

    "Shell execution enabled": r"shell\s*=\s*True",

    "Possible hardcoded password": (
        r"""(?i)\bpassword\s*=\s*["'][^"']{4,}["']"""
    ),

    "Possible hardcoded API key": (
        r"""(?i)\bapi_key\s*=\s*["'][^"']{8,}["']"""
    ),

    "Potential debug output": r"\bprint\s*\("
}


def scan_file(file_path):

    findings = []

    try:

        content = file_path.read_text(
            encoding="utf-8",
            errors="replace"
        )

        lines = content.splitlines()

        for line_number, line in enumerate(lines, start=1):

            stripped = line.strip()

            if stripped.startswith("#"):
                continue

            for issue, pattern in PATTERNS.items():

                if re.search(pattern, line):

                    findings.append({
                        "file": file_path.name,
                        "line": line_number,
                        "issue": issue
                    })

            # Requests without an obvious timeout argument
            if re.search(
                r"\brequests\.(get|post|put|delete|head)\s*\(",
                line
            ):

                if "timeout=" not in line:

                    findings.append({
                        "file": file_path.name,
                        "line": line_number,
                        "issue": "Check HTTP request timeout"
                    })

    except Exception as error:

        findings.append({
            "file": file_path.name,
            "line": 0,
            "issue": "File scanning error: " + str(error)
        })

    return findings


def run_security_scan():

    output_box.delete("1.0", tk.END)

    python_files = [
        file for file in BASE_DIR.glob("*.py")
        if file.resolve() != Path(__file__).resolve()
    ]

    if not python_files:

        messagebox.showwarning(
            "No Files",
            "No Python project files found."
        )

        return

    all_findings = []

    output_box.insert(
        tk.END,
        "AGENTIC AI - SECURITY REVIEW\n"
        + "=" * 65 + "\n\n"
    )

    output_box.insert(
        tk.END,
        f"Files discovered: {len(python_files)}\n\n"
    )

    for file_path in python_files:

        findings = scan_file(file_path)

        all_findings.extend(findings)

        output_box.insert(
            tk.END,
            f"SCANNING: {file_path.name}\n"
        )

        if findings:

            for finding in findings:

                if finding["file"] == file_path.name:

                    output_box.insert(
                        tk.END,
                        f"  WARNING - Line {finding['line']}: "
                        f"{finding['issue']}\n"
                    )

        else:

            output_box.insert(
                tk.END,
                "  No configured pattern detected.\n"
            )

        output_box.insert(tk.END, "\n")

    # Generate report

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    report = {
        "scan_time": datetime.now().isoformat(),
        "project_folder": str(BASE_DIR),
        "files_scanned": len(python_files),
        "total_findings": len(all_findings),
        "findings": all_findings,
        "limitations": (
            "Pattern-based review only. Findings require manual "
            "verification. Absence of findings does not prove security."
        )
    }

    report_path = REPORT_DIR / (
        "security_review_" + timestamp + ".json"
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

    output_box.insert(
        tk.END,
        "\n" + "=" * 65 + "\n"
    )

    output_box.insert(
        tk.END,
        f"FILES SCANNED: {len(python_files)}\n"
    )

    output_box.insert(
        tk.END,
        f"TOTAL WARNINGS: {len(all_findings)}\n"
    )

    output_box.insert(
        tk.END,
        f"\nREPORT SAVED:\n{report_path}\n"
    )

    output_box.insert(
        tk.END,
        "\nManual security review is still required."
    )

    messagebox.showinfo(
        "Security Review Completed",
        f"Files scanned: {len(python_files)}\n"
        f"Warnings: {len(all_findings)}\n\n"
        "JSON report generated successfully."
    )


# GUI

root = tk.Tk()

root.title("PHASE 17.3 - AUTOMATED SECURITY REVIEW")

root.geometry("1050x750")

root.configure(bg="#101820")


title = tk.Label(
    root,
    text="AUTOMATED PROJECT SECURITY REVIEW",
    font=("Arial", 19, "bold"),
    fg="#00e5ff",
    bg="#101820"
)

title.pack(pady=20)


description = tk.Label(
    root,
    text=(
        "Scan project Python files for common security "
        "coding weaknesses."
    ),
    font=("Arial", 11),
    fg="white",
    bg="#101820"
)

description.pack(pady=8)


scan_button = tk.Button(
    root,
    text="START SECURITY SCAN",
    command=run_security_scan,
    font=("Arial", 13, "bold"),
    bg="#007acc",
    fg="white",
    width=30,
    height=2
)

scan_button.pack(pady=20)


output_box = ScrolledText(
    root,
    width=120,
    height=30,
    font=("Consolas", 10)
)

output_box.pack(
    padx=15,
    pady=10,
    fill="both",
    expand=True
)


root.mainloop()
