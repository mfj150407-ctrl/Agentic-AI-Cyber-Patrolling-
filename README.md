# 🛡️ Agentic AI for Cyber Patrolling & Digital Intelligence

### A Local-First, Investigator-Guided Cyber Intelligence Prototype

An intelligent desktop-based cyber investigation prototype designed to organize digital indicators, analyze complaints, correlate threat intelligence and assist investigators through locally running AI.

---

## 🚀 Project Overview

Digital fraud investigations often begin with scattered information such as complaint documents, URLs, domains, phone numbers, email addresses and payment references.

This project aims to bring these fragmented digital clues into a unified investigation workflow using Python, SQLite and locally hosted Large Language Models.

The system combines automated extraction, intelligence correlation, AI-assisted analysis and evidence documentation while maintaining investigator supervision.

## 🎯 Key Features

- **Multi-format Complaint Intake:** Import complaint materials from supported local file formats.
- **Digital Indicator Extraction:** Identify URLs, domains, emails, phone numbers and payment references.
- **Threat Intelligence:** Compare extracted indicators against locally stored intelligence records.
- **Domain Intelligence:** Perform DNS, RDAP, TLS and HTTP-based domain checks.
- **Payment Intelligence:** Extract and examine payment-related indicators using pattern-based analysis.
- **Local AI Assistance:** Analyze complaint narratives using Ollama and Llama 3.2.
- **Investigation Planning:** Generate structured investigation plans with human approval.
- **Evidence Preservation:** Maintain evidence copies and verify integrity using SHA-256 hashes.
- **Reporting:** Generate structured investigation reports.
- **Desktop Dashboard:** Access project modules through a Python-based graphical interface.

## 🧠 Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Tkinter | Desktop graphical interface |
| Ollama | Local LLM execution |
| Llama 3.2 | AI-assisted complaint analysis |
| SQLite | Local intelligence and investigation records |
| SHA-256 | Evidence integrity verification |
| JSON | Structured investigation plans and reports |

## ⚙️ System Architecture

```text
       COMPLAINT INPUT
              |
              v
       FILE PROCESSING
              |
              v
      INDICATOR EXTRACTION
              |
              v
       THREAT INTELLIGENCE
              |
              v
       LOCAL AI ASSISTANCE
         Ollama / Llama 3.2
              |
              v
      INVESTIGATOR REVIEW
              |
              v
      EVIDENCE PRESERVATION
              |
              v
       REPORT GENERATION
```

## 🔄 Investigation Workflow

1. Import complaint or case material.
2. Extract candidate digital indicators.
3. Correlate indicators with local intelligence records.
4. Analyze findings using local AI assistance.
5. Review and approve proposed investigation steps.
6. Preserve selected evidence and verify hashes.
7. Generate structured investigation reports.

## 💻 Installation and Setup

### Requirements

- Windows 10/11
- Python 3.x
- Ollama
- Llama 3.2 model

### Step 1: Install Python

Install Python and ensure it is accessible through Windows Command Prompt.

### Step 2: Install Ollama

Install Ollama and download the model:

```bash
ollama pull llama3.2
```

### Step 3: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 4: Open the Project Folder

```bash
cd Agentic-AI-Cyber-Patrolling
```

### Step 5: Launch the Application

Run the Python application:

```bash
python "CYBER INTELLIGENCE APPLICATION.py"
```

Make sure Ollama is running locally before testing AI functionality.

## 🔐 Responsible Use

This prototype is designed for authorized, passive and investigator-supervised cyber intelligence activities.

- Use lawfully obtained information.
- Use synthetic data for demonstrations.
- Do not attempt unauthorized account access.
- Do not perform unauthorized financial transactions.
- Verify AI-generated findings before making decisions.
- Protect confidential case information.

## ⚠️ Current Limitations

This is a working prototype, not a production-grade forensic investigation platform.

- Some modules are standalone and require further integration.
- Indicator correlation is primarily exact-match.
- Website inspection requires additional security hardening.
- Authentication and audit mechanisms are prototypes.
- Production validation and legal workflow approval remain future requirements.

## 🔮 Future Development

- Advanced indicator correlation.
- Improved investigation automation.
- Stronger security and access controls.
- Enhanced digital evidence management.
- Expanded monitoring and reporting.
- Improved validation using authorized datasets.

## 👨‍💻 Project Developer

**Mohamed Fahim Jaleel**

Mechanical Engineering  
Government College of Technology, Coimbatore

## 📌 Project Identity

**Agentic AI for Cyber Patrolling & Digital Intelligence**

Local-First | Explainable | Human-Supervised

---

*Developed as a hackathon project exploring the integration of local AI, digital intelligence and investigator-guided cyber investigation workflows.*
