import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import json
import os
from datetime import datetime, timezone
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASES = {
    "Threat Intelligence": "cyber_intelligence.db",
    "Evidence Management": "evidence.db",
    "Website Monitoring": "website_monitor.db"
}


def read_database(path):
    """Read available SQLite tables without assuming a fixed schema."""

    result = {}

    if not os.path.exists(path):
        return {"database_status": "Database not found yet"}

    try:
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row

        tables = conn.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table'
            AND name NOT LIKE 'sqlite_%'
        """).fetchall()

        for table_row in tables:
            table_name = table_row["name"]

            # Table names originate from this local SQLite database.
            safe_name = table_name.replace('"', '""')

            rows = conn.execute(
                f'SELECT * FROM "{safe_name}" LIMIT 50'
            ).fetchall()

            result[table_name] = [
                dict(row) for row in rows
            ]

        conn.close()

    except Exception as error:
        return {"database_error": str(error)}

    return result


def collect_project_data():
    snapshot = {}

    for module, filename in DATABASES.items():
        path = os.path.join(BASE_DIR, filename)
        snapshot[module] = read_database(path)

    return snapshot


class IntelligenceReporting:

    def __init__(self, root):

        self.root = root
        self.root.title(
            "AGENTIC AI - INTELLIGENCE REPORTING"
        )
        self.root.geometry("1050x750")
        self.root.configure(bg="#101820")

        self.build_interface()

    def build_interface(self):

        tk.Label(
            self.root,
            text="AUTOMATED CYBER INTELLIGENCE REPORTING",
            font=("Arial", 20, "bold"),
            bg="#101820",
            fg="#00E5FF"
        ).pack(pady=15)

        form = tk.Frame(
            self.root,
            bg="#182630",
            padx=20,
            pady=15
        )
        form.pack(fill="x", padx=20)

        tk.Label(
            form,
            text="Case Reference:",
            bg="#182630",
            fg="white"
        ).grid(row=0, column=0, sticky="w", pady=5)

        self.case_entry = tk.Entry(form, width=45)
        self.case_entry.grid(
            row=0, column=1, padx=10, pady=5
        )

        tk.Label(
            form,
            text="Investigation Title:",
            bg="#182630",
            fg="white"
        ).grid(row=1, column=0, sticky="w", pady=5)

        self.title_entry = tk.Entry(form, width=45)
        self.title_entry.grid(
            row=1, column=1, padx=10, pady=5
        )

        tk.Label(
            form,
            text="Investigation Status:",
            bg="#182630",
            fg="white"
        ).grid(row=2, column=0, sticky="w", pady=5)

        self.status_combo = ttk.Combobox(
            form,
            values=[
                "Under Investigation",
                "Pending Verification",
                "Completed",
                "Requires Further Review"
            ],
            state="readonly",
            width=42
        )
        self.status_combo.current(0)
        self.status_combo.grid(
            row=2, column=1, padx=10, pady=5
        )

        tk.Label(
            form,
            text="Investigation Summary:",
            bg="#182630",
            fg="white"
        ).grid(row=3, column=0, sticky="nw", pady=5)

        self.summary_text = tk.Text(
            form,
            width=65,
            height=6
        )
        self.summary_text.grid(
            row=3, column=1, padx=10, pady=5
        )

        tk.Label(
            form,
            text="Analyst Observations:",
            bg="#182630",
            fg="white"
        ).grid(row=4, column=0, sticky="nw", pady=5)

        self.observations_text = tk.Text(
            form,
            width=65,
            height=5
        )
        self.observations_text.grid(
            row=4, column=1, padx=10, pady=5
        )

        buttons = tk.Frame(
            self.root,
            bg="#101820"
        )
        buttons.pack(pady=20)

        tk.Button(
            buttons,
            text="PREVIEW DATABASE DATA",
            command=self.preview_data,
            bg="#007C91",
            fg="white",
            width=25
        ).pack(side="left", padx=8)

        tk.Button(
            buttons,
            text="GENERATE PDF REPORT",
            command=self.generate_pdf,
            bg="#168A55",
            fg="white",
            width=25
        ).pack(side="left", padx=8)

        tk.Button(
            buttons,
            text="EXPORT JSON REPORT",
            command=self.generate_json,
            bg="#5B4B9A",
            fg="white",
            width=25
        ).pack(side="left", padx=8)

        self.output = tk.Text(
            self.root,
            height=12,
            bg="#182630",
            fg="#00E5FF",
            font=("Consolas", 10)
        )
        self.output.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        self.output.insert(
            "end",
            "Ready to generate your intelligence report.\n"
        )

    def collect_report(self):

        case = self.case_entry.get().strip()
        title = self.title_entry.get().strip()

        if not case or not title:
            messagebox.showwarning(
                "Missing Information",
                "Enter a case reference and investigation title."
            )
            return None

        report = {
            "report_id": datetime.now(
                timezone.utc
            ).strftime("REPORT-%Y%m%d-%H%M%S"),

            "case_reference": case,

            "investigation_title": title,

            "investigation_status": self.status_combo.get(),

            "generated_at_utc": datetime.now(
                timezone.utc
            ).isoformat(),

            "investigation_summary":
                self.summary_text.get(
                    "1.0", "end"
                ).strip(),

            "analyst_observations":
                self.observations_text.get(
                    "1.0", "end"
                ).strip(),

            "database_records": collect_project_data(),

            "limitations": [
                "Database records are included as available.",
                "Missing databases are not treated as clean results.",
                "Automated findings require human verification.",
                "This report does not establish criminal liability."
            ]
        }

        return report

    def preview_data(self):

        report = self.collect_report()

        if report is None:
            return

        self.output.delete("1.0", "end")

        self.output.insert(
            "end",
            "REPORT PREVIEW\n"
            "==============================\n\n"
        )

        self.output.insert(
            "end",
            "Case: " + report["case_reference"] + "\n"
        )

        self.output.insert(
            "end",
            "Title: " + report["investigation_title"] + "\n"
        )

        self.output.insert(
            "end",
            "Status: " + report["investigation_status"] + "\n\n"
        )

        for module, data in report["database_records"].items():

            self.output.insert(
                "end",
                "\n" + module.upper() + "\n"
            )

            self.output.insert(
                "end",
                "-" * 40 + "\n"
            )

            self.output.insert(
                "end",
                json.dumps(
                    data,
                    indent=2,
                    default=str
                )[:5000] + "\n"
            )

        self.output.insert(
            "end",
            "\nPreview complete. Export PDF or JSON when ready.\n"
        )

    def generate_json(self):

        report = self.collect_report()

        if report is None:
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json")],
            initialfile="cyber_intelligence_report.json"
        )

        if not path:
            return

        try:
            with open(
                path, "w", encoding="utf-8"
            ) as file:
                json.dump(
                    report,
                    file,
                    indent=4,
                    ensure_ascii=False,
                    default=str
                )

            messagebox.showinfo(
                "Export Successful",
                "JSON intelligence report generated."
            )

        except Exception as error:
            messagebox.showerror(
                "Export Error",
                str(error)
            )

    def generate_pdf(self):

        report = self.collect_report()

        if report is None:
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            initialfile="cyber_intelligence_report.pdf"
        )

        if not path:
            return

        try:
            document = SimpleDocTemplate(
                path,
                pagesize=A4,
                rightMargin=0.55 * inch,
                leftMargin=0.55 * inch,
                topMargin=0.6 * inch,
                bottomMargin=0.6 * inch
            )

            styles = getSampleStyleSheet()
            story = []

            story.append(
                Paragraph(
                    "CYBER INTELLIGENCE REPORT",
                    styles["Title"]
                )
            )

            story.append(Spacer(1, 15))

            fields = [
                ("Report ID", report["report_id"]),
                ("Case Reference", report["case_reference"]),
                ("Investigation Title", report["investigation_title"]),
                ("Status", report["investigation_status"]),
                ("Generated UTC", report["generated_at_utc"])
            ]

            for label, value in fields:
                story.append(
                    Paragraph(
                        f"<b>{escape(label)}:</b> {escape(str(value))}",
                        styles["Normal"]
                    )
                )
                story.append(Spacer(1, 6))

            story.append(Spacer(1, 15))

            story.append(
                Paragraph(
                    "Investigation Summary",
                    styles["Heading2"]
                )
            )

            summary = report["investigation_summary"] or "Not provided."

            story.append(
                Paragraph(
                    escape(summary).replace("\n", "<br/>"),
                    styles["BodyText"]
                )
            )

            story.append(Spacer(1, 15))

            story.append(
                Paragraph(
                    "Analyst Observations",
                    styles["Heading2"]
                )
            )

            observations = report["analyst_observations"] or "Not provided."

            story.append(
                Paragraph(
                    escape(observations).replace("\n", "<br/>"),
                    styles["BodyText"]
                )
            )

            for module, data in report["database_records"].items():

                story.append(PageBreak())

                story.append(
                    Paragraph(
                        escape(module),
                        styles["Heading1"]
                    )
                )

                story.append(Spacer(1, 10))

                if not data:
                    story.append(
                        Paragraph(
                            "No records available.",
                            styles["BodyText"]
                        )
                    )
                    continue

                for table_name, records in data.items():

                    story.append(
                        Paragraph(
                            escape(table_name),
                            styles["Heading2"]
                        )
                    )

                    if isinstance(records, list):

                        if not records:
                            story.append(
                                Paragraph(
                                    "No records in this table.",
                                    styles["BodyText"]
                                )
                            )

                        for index, record in enumerate(records, 1):

                            story.append(
                                Paragraph(
                                    f"<b>Record {index}</b>",
                                    styles["Heading3"]
                                )
                            )

                            story.append(
                                Paragraph(
                                    escape(
                                        json.dumps(
                                            record,
                                            ensure_ascii=False,
                                            default=str
                                        )
                                    ),
                                    styles["BodyText"]
                                )
                            )

                            story.append(Spacer(1, 8))

                    else:
                        story.append(
                            Paragraph(
                                escape(str(records)),
                                styles["BodyText"]
                            )
                        )

            story.append(PageBreak())

            story.append(
                Paragraph(
                    "Important Limitations",
                    styles["Heading1"]
                )
            )

            for item in report["limitations"]:
                story.append(
                    Paragraph(
                        "• " + escape(item),
                        styles["BodyText"]
                    )
                )
                story.append(Spacer(1, 6))

            document.build(story)

            messagebox.showinfo(
                "PDF Generated",
                "Intelligence report generated successfully."
            )

        except Exception as error:
            messagebox.showerror(
                "PDF Error",
                str(error)
            )


if __name__ == "__main__":

    root = tk.Tk()

    app = IntelligenceReporting(root)

    root.mainloop()
