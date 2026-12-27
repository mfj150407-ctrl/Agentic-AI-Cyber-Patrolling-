import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText

import requests
import socket
import ipaddress
import re
import threading

from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup


# -------------------------------------
# SECURITY: PUBLIC DOMAIN VALIDATION
# -------------------------------------

def validate_public_url(url):

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are allowed.")

    if not parsed.hostname:
        raise ValueError("Invalid website address.")

    if parsed.username or parsed.password:
        raise ValueError("URLs containing credentials are not allowed.")

    hostname = parsed.hostname.lower().rstrip(".")

    if hostname == "localhost":
        raise ValueError("Localhost addresses are not allowed.")

    try:

        addresses = socket.getaddrinfo(
            hostname,
            None,
            type=socket.SOCK_STREAM
        )

        if not addresses:
            raise ValueError("Domain could not be resolved.")

        for address in addresses:

            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                raise ValueError(
                    "Private or non-public IP addresses are blocked."
                )

    except socket.gaierror:
        raise ValueError("Unable to resolve website domain.")

    return url


# -------------------------------------
# SAFE HTTP INSPECTION
# -------------------------------------

def inspect_website(url):

    session = requests.Session()

    # Avoid automatically using system proxy settings.
    session.trust_env = False

    session.headers.update({
        "User-Agent": "CyberIntelligenceResearch/1.0"
    })

    current_url = url
    redirect_history = []

    response = None

    for attempt in range(6):

        validate_public_url(current_url)

        response = session.get(
            current_url,
            timeout=12,
            allow_redirects=False,
            stream=True,
            verify=True
        )

        if response.status_code in (301, 302, 303, 307, 308):

            location = response.headers.get("Location")

            if not location:
                break

            next_url = urljoin(current_url, location)

            redirect_history.append(
                str(response.status_code)
                + " -> "
                + next_url
            )

            response.close()

            if attempt == 5:
                raise ValueError("Maximum redirect limit reached.")

            current_url = next_url

        else:
            break

    if response is None:
        raise ValueError("No website response received.")

    try:

        status = response.status_code
        headers = dict(response.headers)

        content_type = headers.get("Content-Type", "")

        if "text/html" not in content_type.lower():
            return {
                "final_url": current_url,
                "status": status,
                "headers": headers,
                "redirects": redirect_history,
                "html": "",
                "error": "Response is not HTML."
            }

        # Read a limited amount of website content.
        body = response.raw.read(1_000_000, decode_content=True)

        encoding = response.encoding or "utf-8"

        html = body.decode(
            encoding,
            errors="replace"
        )

        return {
            "final_url": current_url,
            "status": status,
            "headers": headers,
            "redirects": redirect_history,
            "html": html,
            "error": None
        }

    finally:

        response.close()
        session.close()


# -------------------------------------
# WEBSITE CONTENT ANALYSIS
# -------------------------------------

def analyse_page(html):

    soup = BeautifulSoup(html, "html.parser")

    text = soup.get_text(" ", strip=True)

    title = (
        soup.title.get_text(strip=True)
        if soup.title else "Not available"
    )

    forms = soup.find_all("form")

    password_fields = soup.find_all(
        "input",
        {"type": re.compile("^password$", re.I)}
    )

    payment_keywords = [
        "payment",
        "upi",
        "bank account",
        "credit card",
        "debit card",
        "wallet",
        "transfer money",
        "pay now"
    ]

    urgency_keywords = [
        "account suspended",
        "verify immediately",
        "urgent action",
        "limited time",
        "account blocked",
        "immediately update",
        "claim reward"
    ]

    impersonation_keywords = [
        "government",
        "official bank",
        "customer support",
        "income tax",
        "police department",
        "aadhaar",
        "pan card"
    ]

    lower_text = text.lower()

    payments = [
        word for word in payment_keywords
        if word in lower_text
    ]

    urgency = [
        word for word in urgency_keywords
        if word in lower_text
    ]

    impersonation = [
        word for word in impersonation_keywords
        if word in lower_text
    ]

    return {
        "title": title,
        "forms": len(forms),
        "password_fields": len(password_fields),
        "payment_keywords": payments,
        "urgency_keywords": urgency,
        "impersonation_keywords": impersonation,
        "text_length": len(text)
    }


# -------------------------------------
# PRELIMINARY RISK ASSESSMENT
# -------------------------------------

def calculate_risk(page, result):

    score = 0
    reasons = []

    if result["status"] >= 400:

        score += 10
        reasons.append(
            "Website returned an HTTP error response."
        )

    if page["password_fields"] > 0:

        score += 15
        reasons.append(
            "Password entry fields detected."
        )

    if page["payment_keywords"]:

        score += 15
        reasons.append(
            "Payment-related language detected."
        )

    if page["urgency_keywords"]:

        score += 15
        reasons.append(
            "Urgency-related language detected."
        )

    if page["impersonation_keywords"]:

        score += 15
        reasons.append(
            "Potential impersonation-related language detected."
        )

    if result["redirects"]:

        score += 5
        reasons.append(
            "One or more redirects detected."
        )

    if not result["final_url"].startswith("https://"):

        score += 10
        reasons.append(
            "Final website URL does not use HTTPS."
        )

    score = min(score, 100)

    if score >= 60:
        classification = "HIGHER REVIEW PRIORITY"

    elif score >= 30:
        classification = "MODERATE REVIEW PRIORITY"

    else:
        classification = "LOWER REVIEW PRIORITY"

    return score, classification, reasons


# -------------------------------------
# INVESTIGATION WORKER
# -------------------------------------

def start_investigation():

    url = url_entry.get().strip()

    if not url:

        messagebox.showwarning(
            "Missing URL",
            "Enter a website URL."
        )

        return

    if "://" not in url:
        url = "https://" + url

    investigate_button.config(state="disabled")

    status_label.config(
        text="Investigating website..."
    )

    threading.Thread(
        target=run_investigation,
        args=(url,),
        daemon=True
    ).start()


def run_investigation(url):

    try:

        result = inspect_website(url)

        report = []

        report.append("WEBSITE INVESTIGATION REPORT")
        report.append("=" * 55)

        report.append(
            "\nOriginal URL: " + url
        )

        report.append(
            "\nFinal URL: " + result["final_url"]
        )

        report.append(
            "\nHTTP Status: " + str(result["status"])
        )

        report.append("\n\n1. REDIRECT HISTORY")

        if result["redirects"]:

            for item in result["redirects"]:
                report.append(item)

        else:
            report.append("No redirects detected.")

        report.append("\n\n2. RESPONSE HEADERS")

        for key, value in result["headers"].items():

            if key.lower() in [
                "server",
                "content-type",
                "content-length",
                "strict-transport-security",
                "x-frame-options"
            ]:

                report.append(
                    key + ": " + str(value)
                )

        if result["error"]:

            report.append(
                "\nWebsite content analysis unavailable: "
                + result["error"]
            )

        else:

            page = analyse_page(result["html"])

            report.append("\n\n3. WEBSITE CONTENT")

            report.append(
                "Page title: " + page["title"]
            )

            report.append(
                "Forms detected: " + str(page["forms"])
            )

            report.append(
                "Password fields: "
                + str(page["password_fields"])
            )

            report.append("\nPayment keywords:")

            report.append(
                str(page["payment_keywords"])
            )

            report.append("\nUrgency keywords:")

            report.append(
                str(page["urgency_keywords"])
            )

            report.append("\nImpersonation keywords:")

            report.append(
                str(page["impersonation_keywords"])
            )

            score, classification, reasons = calculate_risk(
                page,
                result
            )

            report.append("\n\n4. PRELIMINARY RISK ASSESSMENT")

            report.append(
                "Risk indicator score: "
                + str(score) + "/100"
            )

            report.append(
                "Review priority: " + classification
            )

            report.append("\nReasons:")

            for reason in reasons:
                report.append("- " + reason)

        report.append(
            "\n\n5. INVESTIGATION LIMITATIONS"
        )

        report.append(
            "This analysis is based on passive HTTP inspection "
            "and visible HTML content."
        )

        report.append(
            "No forms were submitted and no credentials or "
            "payment information were entered."
        )

        report.append(
            "The score is a prototype heuristic, not a "
            "validated probability of fraud."
        )

        report.append(
            "Human verification is mandatory."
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


# -------------------------------------
# DISPLAY REPORT
# -------------------------------------

def display_report(report):

    output.delete("1.0", tk.END)

    output.insert(
        tk.END,
        report
    )

    investigate_button.config(state="normal")

    status_label.config(
        text="Website investigation completed."
    )


def show_error(error):

    investigate_button.config(state="normal")

    status_label.config(
        text="Investigation failed."
    )

    messagebox.showerror(
        "Investigation Error",
        str(error)
    )


# -------------------------------------
# MAIN WINDOW
# -------------------------------------

root = tk.Tk()

root.title(
    "AGENTIC AI - WEBSITE INVESTIGATION"
)

root.geometry("1000x750")

root.configure(bg="#101820")


heading = tk.Label(

    root,

    text="WEBSITE INVESTIGATION ENGINE",

    font=("Arial", 22, "bold"),

    bg="#101820",

    fg="#00E5FF"
)

heading.pack(pady=20)


url_entry = tk.Entry(

    root,

    font=("Arial", 14),

    width=60
)

url_entry.pack(pady=15)

url_entry.insert(
    0,
    "https://example.com"
)


investigate_button = tk.Button(

    root,

    text="START WEBSITE INVESTIGATION",

    command=start_investigation,

    font=("Arial", 13, "bold"),

    bg="#007C91",

    fg="white",

    padx=20,

    pady=12
)

investigate_button.pack(pady=15)


status_label = tk.Label(

    root,

    text="WEBSITE INVESTIGATION READY",

    font=("Arial", 10),

    bg="#101820",

    fg="#00E676"
)

status_label.pack(pady=10)


output = ScrolledText(

    root,

    font=("Consolas", 10),

    bg="#18232E",

    fg="white",

    padx=15,

    pady=15,

    wrap="word"
)

output.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=15
)


root.mainloop()
