import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText

import socket
import ssl
import requests
import dns.resolver
import threading
import re
from urllib.parse import urlparse


def clean_domain(value):

    value = value.strip()

    if not value:
        raise ValueError("Enter a domain name.")

    if "://" not in value:
        value = "https://" + value

    parsed = urlparse(value)

    domain = (parsed.hostname or "").lower().rstrip(".")

    if not domain or len(domain) > 253:
        raise ValueError("Invalid domain name.")

    if not re.fullmatch(
        r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}",
        domain
    ):
        raise ValueError("Please enter a valid public domain name.")

    return domain


def dns_lookup(domain):

    results = {}

    record_types = ["A", "AAAA", "MX", "NS"]

    for record_type in record_types:

        try:

            answers = dns.resolver.resolve(
                domain,
                record_type,
                lifetime=5
            )

            results[record_type] = [
                answer.to_text() for answer in answers
            ]

        except Exception:

            results[record_type] = ["Not available"]

    return results


def registration_lookup(domain):

    url = "https://rdap.org/domain/" + domain

    try:

        response = requests.get(
            url,
            timeout=15,
            headers={"Accept": "application/rdap+json"}
        )

        if response.status_code != 200:
            return "Registration information unavailable."

        data = response.json()

        registrar = "Not available"

        for entity in data.get("entities", []):

            if "registrar" in entity.get("roles", []):

                registrar = entity.get(
                    "handle",
                    "Not available"
                )

                break

        dates = []

        for event in data.get("events", []):

            dates.append(
                event.get("eventAction", "Unknown")
                + ": "
                + event.get("eventDate", "Unknown")
            )

        return (
            "Registrar: " + registrar + "\n"
            + "\n".join(dates)
        )

    except Exception as error:

        return "RDAP lookup failed: " + str(error)


def tls_lookup(domain):

    try:

        context = ssl.create_default_context()

        with socket.create_connection(
            (domain, 443),
            timeout=7
        ) as connection:

            with context.wrap_socket(
                connection,
                server_hostname=domain
            ) as secure_socket:

                certificate = secure_socket.getpeercert()

        subject = certificate.get("subject", [])
        issuer = certificate.get("issuer", [])

        return (
            "Certificate subject: "
            + str(subject)
            + "\nCertificate issuer: "
            + str(issuer)
            + "\nValid from: "
            + str(certificate.get("notBefore"))
            + "\nValid until: "
            + str(certificate.get("notAfter"))
        )

    except Exception as error:

        return "TLS inspection unavailable: " + str(error)


def website_headers(domain):

    results = []

    for scheme in ["https", "http"]:

        try:

            response = requests.head(
                scheme + "://" + domain,
                timeout=8,
                allow_redirects=False,
                headers={"User-Agent": "CyberIntelligenceResearch/1.0"}
            )

            results.append(
                "Address: " + scheme + "://" + domain
                + "\nHTTP status: "
                + str(response.status_code)
                + "\nServer: "
                + response.headers.get("Server", "Not disclosed")
                + "\nContent-Type: "
                + response.headers.get("Content-Type", "Not disclosed")
            )

            break

        except requests.RequestException as error:

            results.append(
                scheme + " request failed: " + str(error)
            )

    return "\n".join(results)


def investigate():

    value = domain_entry.get().strip()

    if not value:

        messagebox.showwarning(
            "Missing Domain",
            "Enter a domain first."
        )

        return

    investigate_button.config(state="disabled")

    status_label.config(
        text="Collecting domain intelligence..."
    )

    threading.Thread(
        target=run_investigation,
        args=(value,),
        daemon=True
    ).start()


def run_investigation(value):

    try:

        domain = clean_domain(value)

        report = []

        report.append("DOMAIN INTELLIGENCE REPORT")
        report.append("=" * 55)

        report.append("\nDOMAIN: " + domain)

        report.append("\n\n1. DNS INTELLIGENCE")

        dns_results = dns_lookup(domain)

        for record, values in dns_results.items():

            report.append("\n" + record + " RECORDS:")

            for value in values:

                report.append("  " + value)

        report.append("\n\n2. REGISTRATION INTELLIGENCE")

        report.append(
            registration_lookup(domain)
        )

        report.append("\n\n3. TLS CERTIFICATE INTELLIGENCE")

        report.append(
            tls_lookup(domain)
        )

        report.append("\n\n4. WEBSITE RESPONSE")

        report.append(
            website_headers(domain)
        )

        report.append("\n\n5. INVESTIGATION NOTES")

        report.append(
            "- Missing DNS records do not prove malicious activity."
        )

        report.append(
            "- Registration privacy is not proof of fraud."
        )

        report.append(
            "- TLS certificates do not establish website legitimacy."
        )

        report.append(
            "- Findings require independent human verification."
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


def display_report(report):

    output.delete("1.0", tk.END)

    output.insert(tk.END, report)

    investigate_button.config(state="normal")

    status_label.config(
        text="Domain investigation completed."
    )


def show_error(error):

    investigate_button.config(state="normal")

    status_label.config(
        text="Investigation failed."
    )

    messagebox.showerror(
        "Investigation Error",
        error
    )


# MAIN WINDOW
# ---------------- DOMAIN INTELLIGENCE ENGINE ----------------

def clean_domain(value):
    value = value.strip()

    if not value:
        raise ValueError("Enter a domain name.")

    if "://" not in value:
        value = "https://" + value

    parsed = urlparse(value)
    domain = (parsed.hostname or "").lower().rstrip(".")

    if not domain or len(domain) > 253:
        raise ValueError("Invalid domain name.")

    if not re.fullmatch(
        r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}",
        domain
    ):
        raise ValueError("Please enter a valid public domain name.")

    return domain


def dns_lookup(domain):
    results = {}

    for record_type in ["A", "AAAA", "MX", "NS"]:
        try:
            answers = dns.resolver.resolve(
                domain,
                record_type,
                lifetime=5
            )

            results[record_type] = [
                answer.to_text() for answer in answers
            ]

        except Exception:
            results[record_type] = ["Not available"]

    return results


def registration_lookup(domain):
    url = "https://rdap.org/domain/" + domain

    try:
        response = requests.get(
            url,
            timeout=15,
            headers={"Accept": "application/rdap+json"}
        )

        if response.status_code != 200:
            return "Registration information unavailable."

        data = response.json()
        registrar = "Not available"

        for entity in data.get("entities", []):
            if "registrar" in entity.get("roles", []):
                registrar = entity.get("handle", "Not available")
                break

        dates = []

        for event in data.get("events", []):
            dates.append(
                event.get("eventAction", "Unknown")
                + ": "
                + event.get("eventDate", "Unknown")
            )

        return (
            "Registrar: " + registrar + "\n"
            + "\n".join(dates)
        )

    except Exception as error:
        return "RDAP lookup failed: " + str(error)


def tls_lookup(domain):
    try:
        context = ssl.create_default_context()

        with socket.create_connection(
            (domain, 443),
            timeout=7
        ) as connection:

            with context.wrap_socket(
                connection,
                server_hostname=domain
            ) as secure_socket:

                certificate = secure_socket.getpeercert()

        return (
            "Certificate subject: "
            + str(certificate.get("subject"))
            + "\nCertificate issuer: "
            + str(certificate.get("issuer"))
            + "\nValid from: "
            + str(certificate.get("notBefore"))
            + "\nValid until: "
            + str(certificate.get("notAfter"))
        )

    except Exception as error:
        return "TLS inspection unavailable: " + str(error)


def website_headers(domain):
    results = []

    for scheme in ["https", "http"]:
        try:
            response = requests.head(
                scheme + "://" + domain,
                timeout=8,
                allow_redirects=False,
                headers={
                    "User-Agent": "CyberIntelligenceResearch/1.0"
                }
            )

            results.append(
                "Address: " + scheme + "://" + domain
                + "\nHTTP status: " + str(response.status_code)
                + "\nServer: "
                + response.headers.get("Server", "Not disclosed")
                + "\nContent-Type: "
                + response.headers.get("Content-Type", "Not disclosed")
            )

            break

        except requests.RequestException as error:
            results.append(
                scheme + " request failed: " + str(error)
            )

    return "\n".join(results)


# ---------------- END DOMAIN INTELLIGENCE ENGINE ----------------

root = tk.Tk()

root.title("AGENTIC AI - DOMAIN INTELLIGENCE")

root.geometry("950x750")

root.configure(bg="#101820")

title = tk.Label(
    root,
    text="DOMAIN INTELLIGENCE ENGINE",
    font=("Arial", 22, "bold"),
    bg="#101820",
    fg="#00E5FF"
)

title.pack(pady=20)

domain_entry = tk.Entry(
    root,
    font=("Arial", 14),
    width=55
)

domain_entry.pack(pady=10)

domain_entry.insert(
    0,
    "example.com"
)

investigate_button = tk.Button(
    root,
    text="INVESTIGATE DOMAIN",
    command=investigate,
    font=("Arial", 13, "bold"),
    bg="#007C91",
    fg="white",
    padx=20,
    pady=12
)

investigate_button.pack(pady=15)

status_label = tk.Label(
    root,
    text="DOMAIN INTELLIGENCE READY",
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
