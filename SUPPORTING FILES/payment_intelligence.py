import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText
import re
import threading


# ---------------------------------------
# PAYMENT INDICATOR EXTRACTION
# ---------------------------------------

def extract_payment_indicators(text):

    patterns = {

        "UPI IDs":
            r'\b[A-Za-z0-9._-]{2,}@[A-Za-z][A-Za-z0-9.-]*\b',

        "Payment URLs":
            r'https?://[^\s<>"\']+',

        "IFSC Codes":
            r'\b[A-Z]{4}0[A-Z0-9]{6}\b',

        "Possible Bank Account Numbers":
            r'(?<!\d)\d{9,18}(?!\d)',

        "Bitcoin Addresses":
            r'\b(?:bc1[a-z0-9]{25,62}|[13][a-km-zA-HJ-NP-Z1-9]{25,34})\b',

        "Ethereum Addresses":
            r'\b0x[a-fA-F0-9]{40}\b'

    }

    results = {}

    for category, pattern in patterns.items():

        matches = re.findall(
            pattern,
            text,
            re.IGNORECASE
        )

        results[category] = sorted(set(matches))

    return results


# ---------------------------------------
# MASK SENSITIVE NUMBERS
# ---------------------------------------

def mask_account_numbers(values):

    masked = []

    for value in values:

        if len(value) > 4:

            masked.append(
                "*" * (len(value) - 4) + value[-4:]
            )

        else:

            masked.append("****")

    return masked


def detect_card_numbers(text):

    pattern = r'(?<!\d)(?:\d[ -]?){13,19}(?!\d)'

    matches = re.findall(pattern, text)

    results = []

    for value in matches:

        digits = re.sub(r'\D', '', value)

        if 13 <= len(digits) <= 19:

            results.append(
                "*" * (len(digits) - 4) + digits[-4:]
            )

    return sorted(set(results))


# ---------------------------------------
# PAYMENT RISK INDICATORS
# ---------------------------------------

def generate_risk_notes(indicators, card_numbers):

    notes = []

    if indicators["UPI IDs"]:

        notes.append(
            "UPI identifiers were found. Verify ownership "
            "through authorised channels."
        )

    if indicators["Payment URLs"]:

        notes.append(
            "Payment-related URLs require independent "
            "verification of their destination and ownership."
        )

    if indicators["IFSC Codes"]:

        notes.append(
            "IFSC codes were identified. Confirm bank details "
            "using authorised banking sources."
        )

    if indicators["Possible Bank Account Numbers"]:

        notes.append(
            "Possible bank account numbers were detected. "
            "Values are masked in this report."
        )

    if card_numbers:

        notes.append(
            "Possible card numbers were detected. "
            "Only the final four digits are displayed."
        )

    if indicators["Bitcoin Addresses"] or indicators["Ethereum Addresses"]:

        notes.append(
            "Cryptocurrency wallet identifiers were detected. "
            "Ownership and transaction associations require "
            "independent verification."
        )

    if not notes:

        notes.append(
            "No supported payment indicators were detected."
        )

    notes.append(
        "Presence of a payment identifier alone does not "
        "establish fraud."
    )

    return notes


# ---------------------------------------
# ANALYSIS FUNCTION
# ---------------------------------------

def analyse_payment():

    text = input_box.get("1.0", tk.END).strip()

    if not text:

        messagebox.showwarning(
            "Missing Information",
            "Enter complaint information first."
        )

        return

    analyse_button.config(state="disabled")

    status_label.config(
        text="Analysing payment indicators..."
    )

    threading.Thread(
        target=run_analysis,
        args=(text,),
        daemon=True
    ).start()


def run_analysis(text):

    try:

        indicators = extract_payment_indicators(text)

        cards = detect_card_numbers(text)

        notes = generate_risk_notes(
            indicators,
            cards
        )

        report = []

        report.append("PAYMENT INTELLIGENCE REPORT")
        report.append("=" * 55)

        for category, values in indicators.items():

            report.append("\n" + category)

            if category == "Possible Bank Account Numbers":

                values = mask_account_numbers(values)

            if values:

                for value in values:

                    report.append("  - " + value)

            else:

                report.append("  Not found")

        report.append("\nPossible Card Numbers")

        if cards:

            for card in cards:

                report.append("  - " + card)

        else:

            report.append("  Not found")

        report.append("\nRISK OBSERVATIONS")

        for note in notes:

            report.append("  - " + note)

        report.append(
            "\n\nCLASSIFICATION: HUMAN REVIEW REQUIRED"
        )

        report.append(
            "\nThis is an automated preliminary analysis. "
            "No payment, transaction or account verification "
            "has been performed."
        )

        final_report = "\n".join(report)

        root.after(
            0,
            display_report,
            final_report
        )

    except Exception as error:

        root.after(
            0,
            show_error,
            str(error)
        )


# ---------------------------------------
# DISPLAY REPORT
# ---------------------------------------

def display_report(report):

    output.delete("1.0", tk.END)

    output.insert(
        tk.END,
        report
    )

    analyse_button.config(state="normal")

    status_label.config(
        text="Payment intelligence analysis completed."
    )


def show_error(error):

    analyse_button.config(state="normal")

    status_label.config(
        text="Analysis failed."
    )

    messagebox.showerror(
        "Error",
        str(error)
    )


# ---------------------------------------
# MAIN WINDOW
# ---------------------------------------

root = tk.Tk()

root.title(
    "AGENTIC AI - PAYMENT INTELLIGENCE"
)

root.geometry("950x750")

root.configure(bg="#101820")


heading = tk.Label(

    root,

    text="PAYMENT INTELLIGENCE ENGINE",

    font=("Arial", 22, "bold"),

    bg="#101820",

    fg="#00E5FF"
)

heading.pack(pady=20)


instruction = tk.Label(

    root,

    text="Enter synthetic or authorised complaint information",

    font=("Arial", 11),

    bg="#101820",

    fg="white"
)

instruction.pack(pady=10)


input_box = ScrolledText(

    root,

    height=12,

    font=("Arial", 11),

    bg="#18232E",

    fg="white",

    insertbackground="white",

    padx=10,

    pady=10
)

input_box.pack(
    padx=20,
    fill="both",
    expand=True
)


analyse_button = tk.Button(

    root,

    text="ANALYSE PAYMENT INDICATORS",

    command=analyse_payment,

    font=("Arial", 13, "bold"),

    bg="#007C91",

    fg="white",

    padx=20,

    pady=12
)

analyse_button.pack(pady=15)


status_label = tk.Label(

    root,

    text="PAYMENT INTELLIGENCE READY",

    font=("Arial", 10),

    bg="#101820",

    fg="#00E676"
)

status_label.pack(pady=10)


output = ScrolledText(

    root,

    height=15,

    font=("Consolas", 10),

    bg="#18232E",

    fg="white",

    padx=15,

    pady=15

)

output.pack(
    padx=20,
    pady=15,
    fill="both",
    expand=True
)


root.mainloop()
