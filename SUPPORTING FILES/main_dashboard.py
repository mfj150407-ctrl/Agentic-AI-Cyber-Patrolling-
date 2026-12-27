import tkinter as tk
from tkinter import messagebox
import subprocess
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODULES = [
    ("Complaint Ingestion", "multi_format_ingestion.py"),
    ("AI Complaint Analyzer", "cyber_complaint_analyzer.py"),
    ("Unified AI Analyzer", "unified_cyber_intelligence.py"),
    ("Domain Intelligence", "domain_intelligence.py"),
    ("Payment Intelligence", "payment_intelligence.py"),
    ("Website Investigation", "website_investigation.py"),
    ("Threat Intelligence", "threat_intelligence.py"),
    ("Evidence Manager", "evidence_manager.py"),
    ("Website Monitor", "website_monitor.py"),
    ("Intelligence Reporting", "intelligence_reporting.py")
]


class CyberDashboard:

    def __init__(self, root):

        self.root = root
        self.root.title(
            "AGENTIC AI - CYBER PATROLLING & DIGITAL INTELLIGENCE"
        )

        self.root.geometry("1100x750")
        self.root.configure(bg="#0B1520")

        self.running_processes = []

        self.build_interface()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_application
        )

    def build_interface(self):

        header = tk.Frame(
            self.root,
            bg="#101F30",
            height=130
        )
        header.pack(fill="x")

        tk.Label(
            header,
            text="AGENTIC AI",
            font=("Arial", 30, "bold"),
            bg="#101F30",
            fg="#00E5FF"
        ).pack(pady=(20, 3))

        tk.Label(
            header,
            text="CYBER PATROLLING & DIGITAL INTELLIGENCE",
            font=("Arial", 13, "bold"),
            bg="#101F30",
            fg="white"
        ).pack()

        tk.Label(
            self.root,
            text="INVESTIGATION MODULES",
            font=("Arial", 16, "bold"),
            bg="#0B1520",
            fg="#FFD166"
        ).pack(pady=20)

        grid = tk.Frame(
            self.root,
            bg="#0B1520"
        )
        grid.pack(padx=30)

        for index, (name, filename) in enumerate(MODULES):

            row = index // 2
            col = index % 2

            button = tk.Button(
                grid,
                text=name.upper(),
                font=("Arial", 12, "bold"),
                width=35,
                height=2,
                bg="#17334A",
                fg="white",
                activebackground="#007C91",
                activeforeground="white",
                command=lambda f=filename, n=name:
                    self.launch_module(f, n)
            )

            button.grid(
                row=row,
                column=col,
                padx=15,
                pady=10
            )

        tk.Label(
            self.root,
            text="SYSTEM STATUS",
            font=("Arial", 14, "bold"),
            bg="#0B1520",
            fg="#00E5FF"
        ).pack(pady=(20, 5))

        self.status = tk.Label(
            self.root,
            text="READY - ALL MODULES AVAILABLE FOR LAUNCH",
            font=("Arial", 11),
            bg="#0B1520",
            fg="#168A55"
        )
        self.status.pack(pady=5)

        tk.Label(
            self.root,
            text=(
                "Human verification required | "
                "Authorized investigations only"
            ),
            font=("Arial", 9),
            bg="#0B1520",
            fg="#AAB7C4"
        ).pack(side="bottom", pady=12)

    def launch_module(self, filename, name):

        path = os.path.join(BASE_DIR, filename)

        if not os.path.isfile(path):
            messagebox.showerror(
                "Module Not Found",
                f"Cannot find:\n{filename}\n\n"
                "Make sure all Python files are in the same folder."
            )
            return

        try:

            process = subprocess.Popen(
                [sys.executable, path],
                cwd=BASE_DIR
            )

            self.running_processes.append(process)

            self.status.config(
                text=f"LAUNCHED: {name}",
                fg="#00E5FF"
            )

        except Exception as error:

            messagebox.showerror(
                "Launch Error",
                str(error)
            )

    def close_application(self):

        if messagebox.askyesno(
            "Exit",
            "Close the master dashboard?"
        ):
            self.root.destroy()


if __name__ == "__main__":

    root = tk.Tk()

    app = CyberDashboard(root)

    root.mainloop()
