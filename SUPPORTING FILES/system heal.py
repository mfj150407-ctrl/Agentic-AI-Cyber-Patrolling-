import tkinter as tk
from tkinter import ttk
import os
import sys
import sqlite3
import importlib.util
import requests
import threading
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODULES = [
    "main_dashboard.py",
    "multi_format_ingestion.py",
    "cyber_complaint_analyzer.py",
    "unified_cyber_intelligence.py",
    "domain_intelligence.py",
    "payment_intelligence.py",
    "website_investigation.py",
    "threat_intelligence.py",
    "evidence_manager.py",
    "website_monitor.py",
    "intelligence_reporting.py",
    "agentic_orchestrator.py"
]

DATABASES = [
    "cyber_intelligence.db",
    "evidence.db",
    "website_monitor.db"
]

PACKAGES = [
    "pandas",
    "openpyxl",
    "pypdf",
    "docx",
    "requests",
    "dns",
    "bs4",
    "reportlab"
]


class SystemHealthMonitor:

    def __init__(self, root):

        self.root = root

        self.root.title(
            "AGENTIC AI - SYSTEM HEALTH MONITOR"
        )

        self.root.geometry("950x700")
        self.root.configure(bg="#101820")

        self.build_interface()

    def build_interface(self):

        tk.Label(
            self.root,
            text="SYSTEM HEALTH MONITOR",
            font=("Arial", 25, "bold"),
            bg="#101820",
            fg="#00E5FF"
        ).pack(pady=20)

        tk.Label(
            self.root,
            text="AGENTIC AI CYBER PATROLLING PLATFORM",
            font=("Arial", 12),
            bg="#101820",
            fg="white"
        ).pack()

        self.table = ttk.Treeview(
            self.root,
            columns=("Component", "Status", "Details"),
            show="headings",
            height=18
        )

        self.table.heading(
            "Component", text="COMPONENT"
        )

        self.table.heading(
            "Status", text="STATUS"
        )

        self.table.heading(
            "Details", text="DETAILS"
        )

        self.table.column("Component", width=250)
        self.table.column("Status", width=120)
        self.table.column("Details", width=520)

        self.table.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        tk.Button(
            self.root,
            text="RUN COMPLETE SYSTEM CHECK",
            command=self.run_check,
            bg="#007C91",
            fg="white",
            font=("Arial", 12, "bold"),
            width=30,
            height=2
        ).pack(pady=10)

        self.status = tk.Label(
            self.root,
            text="READY",
            bg="#101820",
            fg="#FFD166"
        )

        self.status.pack(pady=10)

    def add_result(self, component, status, details):

        self.table.insert(
            "",
            "end",
            values=(component, status, details)
        )

    def run_check(self):

        for item in self.table.get_children():
            self.table.delete(item)

        self.status.config(
            text="RUNNING SYSTEM CHECK..."
        )

        threading.Thread(
            target=self.perform_checks,
            daemon=True
        ).start()

    def report(self, component, status, details):

        self.root.after(
            0,
            lambda: self.add_result(
                component,
                status,
                details
            )
        )

    def perform_checks(self):

        # 1. Python

        self.report(
            "Python Environment",
            "PASS",
            sys.version.split()[0]
        )

        # 2. Project Modules

        for filename in MODULES:

            path = os.path.join(
                BASE_DIR,
                filename
            )

            if os.path.isfile(path):

                self.report(
                    filename,
                    "PASS",
                    "Python file found"
                )

            else:

                self.report(
                    filename,
                    "MISSING",
                    "File not found in project folder"
                )

        # 3. Python Dependencies

        for package in PACKAGES:

            try:

                installed = (
                    importlib.util.find_spec(package)
                    is not None
                )

                if installed:

                    self.report(
                        package,
                        "PASS",
                        "Package installed"
                    )

                else:

                    self.report(
                        package,
                        "MISSING",
                        "Install required"
                    )

            except (ImportError, ValueError):

                self.report(
                    package,
                    "MISSING",
                    "Package unavailable"
                )

        # 4. SQLite Databases

        for database in DATABASES:

            path = os.path.join(
                BASE_DIR,
                database
            )

            if not os.path.isfile(path):

                self.report(
                    database,
                    "NOT CREATED",
                    "Database will be created when its module runs"
                )

                continue

            try:

                connection = sqlite3.connect(path)

                connection.execute(
                    "SELECT 1"
                )

                connection.close()

                self.report(
                    database,
                    "PASS",
                    "Database accessible"
                )

            except Exception as error:

                self.report(
                    database,
                    "ERROR",
                    str(error)
                )

        # 5. Ollama API

        try:

            response = requests.get(
                "http://localhost:11434/api/tags",
                timeout=5
            )

            response.raise_for_status()

            self.report(
                "Ollama Local API",
                "PASS",
                "Local AI service responding"
            )

            models = response.json().get(
                "models", []
            )

            model_found = any(
                model.get("name", "").split(":")[0]
                == "llama3.2"
                for model in models
            )

            if model_found:

                self.report(
                    "Llama 3.2",
                    "PASS",
                    "Model available locally"
                )

            else:

                self.report(
                    "Llama 3.2",
                    "MISSING",
                    "Model not found in Ollama"
                )

        except Exception:

            self.report(
                "Ollama Local API",
                "OFFLINE",
                "Start Ollama and run the check again"
            )

        self.root.after(
            0,
            lambda: self.status.config(
                text="SYSTEM CHECK COMPLETED"
            )
        )


if __name__ == "__main__":

    root = tk.Tk()

    app = SystemHealthMonitor(root)

    root.mainloop()
