import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime

# ---------------- CONFIGURATION ----------------

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# ---------------- MAIN APPLICATION ----------------

class CyberCommandCenter(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Cyber Intelligence Command Center")
        self.geometry("1250x750")
        self.minsize(1050, 650)

        self.configure(fg_color="#0B1120")

        self.create_sidebar()
        self.create_workspace()

        self.show_page("Dashboard")

    # ---------------- SIDEBAR ----------------

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=250,
            corner_radius=0,
            fg_color="#111827"
        )

        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        title = ctk.CTkLabel(
            self.sidebar,
            text="CYBER\nINTELLIGENCE",
            font=("Arial", 23, "bold"),
            text_color="#38BDF8"
        )

        title.pack(pady=(35, 5))

        subtitle = ctk.CTkLabel(
            self.sidebar,
            text="COMMAND CENTER",
            font=("Arial", 11, "bold"),
            text_color="#94A3B8"
        )

        subtitle.pack(pady=(0, 30))

        self.menu_buttons = {}

        menu_items = [
            "Dashboard",
            "Complaint Analysis",
            "Indicator Extraction",
            "Domain Intelligence",
            "Website Investigation",
            "Payment Intelligence",
            "Threat Intelligence",
            "AI Investigation",
            "Evidence Manager",
            "Website Monitoring",
            "Reports",
            "System Health",
            "Settings"
        ]

        for item in menu_items:

            button = ctk.CTkButton(
                self.sidebar,
                text="   " + item,
                anchor="w",
                height=38,
                corner_radius=8,
                fg_color="transparent",
                hover_color="#1E293B",
                text_color="#CBD5E1",
                font=("Arial", 13),
                command=lambda name=item: self.show_page(name)
            )

            button.pack(fill="x", padx=15, pady=3)

            self.menu_buttons[item] = button

        footer = ctk.CTkLabel(
            self.sidebar,
            text="LOCAL INTELLIGENCE SYSTEM\nVersion 1.0",
            font=("Arial", 10),
            text_color="#64748B"
        )

        footer.pack(side="bottom", pady=25)

    # ---------------- MAIN WORKSPACE ----------------

    def create_workspace(self):

        self.workspace = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color="#0B1120"
        )

        self.workspace.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.header = ctk.CTkFrame(
            self.workspace,
            height=75,
            corner_radius=0,
            fg_color="#111827"
        )

        self.header.pack(fill="x")
        self.header.pack_propagate(False)

        self.page_title = ctk.CTkLabel(
            self.header,
            text="Dashboard",
            font=("Arial", 22, "bold"),
            text_color="white"
        )

        self.page_title.pack(side="left", padx=30)

        self.clock = ctk.CTkLabel(
            self.header,
            text="",
            font=("Arial", 12),
            text_color="#38BDF8"
        )

        self.clock.pack(side="right", padx=30)

        self.content = ctk.CTkFrame(
            self.workspace,
            fg_color="transparent"
        )

        self.content.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

        self.update_clock()

    # ---------------- CLOCK ----------------

    def update_clock(self):

        current_time = datetime.now().strftime(
            "%d-%m-%Y     %I:%M:%S %p"
        )

        self.clock.configure(text=current_time)

        self.after(1000, self.update_clock)

    # ---------------- PAGE NAVIGATION ----------------

    def show_page(self, page_name):

        for widget in self.content.winfo_children():
            widget.destroy()

        self.page_title.configure(text=page_name)

        for name, button in self.menu_buttons.items():

            if name == page_name:
                button.configure(
                    fg_color="#075985",
                    text_color="white"
                )
            else:
                button.configure(
                    fg_color="transparent",
                    text_color="#CBD5E1"
                )

        if page_name == "Dashboard":
            self.dashboard_page()

        else:
            self.placeholder_page(page_name)

    # ---------------- DASHBOARD PAGE ----------------

    def dashboard_page(self):

        welcome = ctk.CTkLabel(
            self.content,
            text="Cyber Intelligence Dashboard",
            font=("Arial", 27, "bold"),
            text_color="white"
        )

        welcome.pack(anchor="w", pady=(5, 5))

        description = ctk.CTkLabel(
            self.content,
            text="Unified platform for cyber patrolling and digital intelligence.",
            font=("Arial", 13),
            text_color="#94A3B8"
        )

        description.pack(anchor="w", pady=(0, 25))

        cards = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        cards.pack(fill="x", pady=10)

        card_data = [
            ("COMPLAINTS", "Ready for integration"),
            ("THREAT INTELLIGENCE", "Local database"),
            ("EVIDENCE", "Evidence repository"),
            ("AI ENGINE", "Ollama integration")
        ]

        for title, value in card_data:

            card = ctk.CTkFrame(
                cards,
                width=210,
                height=125,
                fg_color="#172235",
                corner_radius=12
            )

            card.pack(
                side="left",
                expand=True,
                fill="both",
                padx=7
            )

            card.pack_propagate(False)

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 12, "bold"),
                text_color="#38BDF8"
            ).pack(pady=(25, 10))

            ctk.CTkLabel(
                card,
                text=value,
                font=("Arial", 13),
                text_color="white"
            ).pack()

        section = ctk.CTkLabel(
            self.content,
            text="INVESTIGATION MODULES",
            font=("Arial", 16, "bold"),
            text_color="white"
        )

        section.pack(anchor="w", pady=(35, 15))

        info = ctk.CTkLabel(
            self.content,
            text=(
                "Select any module from the navigation panel.\n\n"
                "Your investigation tools will gradually be integrated "
                "into this single application window."
            ),
            justify="left",
            font=("Arial", 14),
            text_color="#94A3B8"
        )

        info.pack(anchor="w", pady=10)

        status = ctk.CTkLabel(
            self.content,
            text="● APPLICATION ONLINE",
            font=("Arial", 13, "bold"),
            text_color="#22C55E"
        )

        status.pack(anchor="w", pady=(30, 5))

    # ---------------- PLACEHOLDER PAGES ----------------

    def placeholder_page(self, page_name):

        heading = ctk.CTkLabel(
            self.content,
            text=page_name,
            font=("Arial", 27, "bold"),
            text_color="#38BDF8"
        )

        heading.pack(anchor="w", pady=(20, 10))

        description = ctk.CTkLabel(
            self.content,
            text=(
                "This module will be integrated into the "
                "Cyber Intelligence Command Center.\n\n"
                "The existing backend files will be connected "
                "without opening separate application windows."
            ),
            font=("Arial", 14),
            text_color="#CBD5E1",
            justify="left"
        )

        description.pack(anchor="w", pady=15)


# ---------------- APPLICATION START ----------------

if __name__ == "__main__":

    app = CyberCommandCenter()

    app.mainloop()
