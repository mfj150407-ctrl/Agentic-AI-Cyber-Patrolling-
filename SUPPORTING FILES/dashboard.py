import tkinter as tk
from tkinter import ttk

# Main Window
root = tk.Tk()
root.title("AGENTIC AI - CYBER INTELLIGENCE")
root.geometry("1100x650")
root.configure(bg="#101820")

# Heading
heading = tk.Label(
    root,
    text="AGENTIC AI",
    font=("Arial", 28, "bold"),
    fg="#00FFAA",
    bg="#101820"
)
heading.pack(pady=10)

subheading = tk.Label(
    root,
    text="CYBER PATROLLING & DIGITAL INTELLIGENCE",
    font=("Arial", 14),
    fg="white",
    bg="#101820"
)
subheading.pack(pady=5)

# Dashboard Frame
frame = tk.Frame(root, bg="#101820")
frame.pack(pady=30)

# Dashboard Information
modules = [
    ("NCRP COMPLAINTS", "Waiting for Data"),
    ("CYBER INDICATORS", "0 Detected"),
    ("WEBSITE INVESTIGATION", "Not Started"),
    ("DOMAIN INTELLIGENCE", "Not Started"),
    ("PAYMENT INTELLIGENCE", "Not Started"),
    ("AI RISK ASSESSMENT", "Not Started")
]

for i, (title, status) in enumerate(modules):

    card = tk.Frame(
        frame,
        bg="#1C2B36",
        width=300,
        height=130,
        highlightbackground="#00FFAA",
        highlightthickness=1
    )

    card.grid(
        row=i//3,
        column=i%3,
        padx=15,
        pady=15
    )

    card.pack_propagate(False)

    tk.Label(
        card,
        text=title,
        font=("Arial", 12, "bold"),
        fg="#00FFAA",
        bg="#1C2B36"
    ).pack(pady=15)

    tk.Label(
        card,
        text=status,
        font=("Arial", 11),
        fg="white",
        bg="#1C2B36"
    ).pack()

# Footer
footer = tk.Label(
    root,
    text="AI-POWERED CYBER INTELLIGENCE SYSTEM | VERSION 1.0",
    font=("Arial", 9),
    fg="gray",
    bg="#101820"
)

footer.pack(side="bottom", pady=15)

# Run Application
root.mainloop()
