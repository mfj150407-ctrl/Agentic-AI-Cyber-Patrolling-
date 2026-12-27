AGENTIC AI CYBER INTELLIGENCE COMMAND CENTER - SINGLE WINDOW BUILD

MAIN APPLICATION
  cyber_command_center_integrated.py

IMPORTANT
  Run ONLY cyber_command_center_integrated.py.
  The application code for the main pages and their function definitions is
  consolidated into this one Python file. It does not launch the old module
  windows and does not import the old project .py modules at runtime.

PROJECT DATA
  Keep these files/folders beside the main Python file:
    cyber_intelligence.db
    evidence.db
    website_monitor.db
    investigator_accounts.db
    evidence/

  The database files preserve the project's existing records. The evidence
  folder stores registered evidence copies. These are data files, not separate
  applications.

INSTALL DEPENDENCIES (run in terminal)
  python -m pip install customtkinter requests dnspython beautifulsoup4 pandas pypdf python-docx openpyxl reportlab

RUN
  python cyber_command_center_integrated.py

LOCAL AI (optional, for AI complaint analysis and investigation planning)
  Install/start Ollama, then run:
    ollama pull llama3.2:3b
    ollama serve

  If Ollama is not running, non-AI features remain available; AI pages report
  that the local AI service is unavailable.

NOTES
  - All menu pages render inside the same main application window.
  - Website investigation blocks private/non-public IP destinations and checks
    redirect targets. Only inspect websites you are authorised to investigate.
  - Website monitoring is intended for owned or authorised websites.
  - Automated indicators, risk scores and AI recommendations are preliminary;
    they are not proof of wrongdoing and require human verification.
  - This build passed Python syntax compilation and isolated tests of domain
    cleaning, indicator/payment extraction, threat database add/search/correlation,
    evidence hashing/verification, and investigator authentication.
  - GUI launch was not runtime-tested in the build environment because
    customtkinter was not installed there. Install the dependencies above and
    run the application on your desktop/lab computer for the GUI test.
