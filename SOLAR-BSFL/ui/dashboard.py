
import customtkinter as ctk
import tkinter as tk

from tkinter import ttk, messagebox
from datetime import datetime

from fuzzy_logic.controller import fuzzy_controller
from simulation.manual_input import validate_inputs
from database.logger import save_simulation, get_history, clear_history

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class BSFLDashboard(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("SOLAR-BSFL | Fuzzy Logic Dashboard")
        self.geometry("1280x850")
        self.minsize(1050, 720)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green")

        self.configure(fg_color="#101820")

        self.current_result = None

        self.create_layout()
        self.show_dashboard()

    # =====================================
    # MAIN LAYOUT
    # =====================================

    def create_layout(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color="#17232D"
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        self.content = ctk.CTkFrame(
            self,
            fg_color="#101820",
            corner_radius=0
        )

        self.content.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.create_sidebar()

    # =====================================
    # SIDEBAR
    # =====================================

    def create_sidebar(self):

        ctk.CTkLabel(
            self.sidebar,
            text="SOLAR-BSFL",
            font=("Arial", 26, "bold"),
            text_color="#3BDB9B"
        ).pack(pady=(30, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="FUZZY CONTROL SYSTEM",
            font=("Arial", 12),
            text_color="gray"
        ).pack(pady=(0, 30))

        self.nav_dashboard = ctk.CTkButton(
            self.sidebar,
            text="Dashboard",
            anchor="w",
            command=self.show_dashboard
        )
        self.nav_dashboard.pack(fill="x", padx=15, pady=5)

        self.nav_simulation = ctk.CTkButton(
            self.sidebar,
            text="Manual Simulation",
            anchor="w",
            command=self.show_simulation
        )
        self.nav_simulation.pack(fill="x", padx=15, pady=5)

        self.nav_history = ctk.CTkButton(
            self.sidebar,
            text="History & Graphs",
            anchor="w",
            command=self.show_history
        )
        self.nav_history.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(
            self.sidebar,
            text="SYSTEM MODE",
            font=("Arial", 12, "bold"),
            text_color="gray"
        ).pack(pady=(40, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="MANUAL SIMULATION",
            font=("Arial", 13, "bold"),
            text_color="#3BDB9B"
        ).pack(pady=5)

        ctk.CTkLabel(
            self.sidebar,
            text="No hardware connected",
            font=("Arial", 11),
            text_color="gray"
        ).pack(pady=5)

        ctk.CTkLabel(
            self.sidebar,
            text="Prototype v1.0",
            font=("Arial", 11),
            text_color="gray"
        ).pack(side="bottom", pady=20)

    # =====================================
    # CONTENT CLEAR
    # =====================================

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    # =====================================
    # HEADER
    # =====================================

    def create_header(self, title, subtitle):

        header = ctk.CTkFrame(
            self.content,
            fg_color="#17232D",
            corner_radius=15
        )

        header.pack(
            fill="x",
            padx=20,
            pady=(20, 10)
        )

        ctk.CTkLabel(
            header,
            text=title,
            font=("Arial", 25, "bold"),
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(15, 5)
        )

        ctk.CTkLabel(
            header,
            text=subtitle,
            font=("Arial", 13),
            text_color="gray",
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 15)
        )

    # =====================================
    # DASHBOARD
    # =====================================

    def show_dashboard(self):

        self.clear_content()

        self.create_header(
            "SOLAR-BSFL Dashboard",
            "Black Soldier Fly Larvae Bioconversion Monitoring"
        )

        stats = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        stats.pack(fill="x", padx=20, pady=10)

        stats.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1
        )

        self.create_stat_card(
            stats,
            "Temperature",
            "38.5 °C",
            "#D97706",
            0
        )

        self.create_stat_card(
            stats,
            "Moisture",
            "82 %",
            "#0D9488",
            1
        )

        self.create_stat_card(
            stats,
            "Solar Voltage",
            "12.8 V",
            "#F59E0B",
            2
        )

        self.create_stat_card(
            stats,
            "Battery",
            "78 %",
            "#16A34A",
            3
        )

        # Output panel
        output = ctk.CTkFrame(
            self.content,
            fg_color="#17232D",
            corner_radius=15
        )

        output.pack(
            fill="x",
            padx=20,
            pady=10
        )

        ctk.CTkLabel(
            output,
            text="FUZZY CONTROL OUTPUT",
            font=("Arial", 20, "bold")
        ).pack(pady=(20, 10))

        ctk.CTkLabel(
            output,
            text="53.64%",
            font=("Arial", 45, "bold"),
            text_color="#3BDB9B"
        ).pack(pady=5)

        ctk.CTkLabel(
            output,
            text="MODERATE VENTILATION",
            font=("Arial", 18, "bold")
        ).pack(pady=5)

        bar = ctk.CTkProgressBar(
            output,
            height=25,
            progress_color="#3BDB9B"
        )

        bar.pack(fill="x", padx=30, pady=15)
        bar.set(0.5364)

        ctk.CTkLabel(
            output,
            text="DEMO RESULT - SAMPLE DATA",
            text_color="gray",
            font=("Arial", 12)
        ).pack(pady=(0, 20))

        # Recommendations
        recommendation = ctk.CTkFrame(
            self.content,
            fg_color="#17232D",
            corner_radius=15
        )

        recommendation.pack(
            fill="x",
            padx=20,
            pady=10
        )

        ctk.CTkLabel(
            recommendation,
            text="SYSTEM RECOMMENDATION",
            font=("Arial", 18, "bold")
        ).pack(pady=(15, 10))

        ctk.CTkLabel(
            recommendation,
            text="Moderate ventilation output",
            font=("Arial", 16),
            text_color="#3BDB9B"
        ).pack(pady=5)

        ctk.CTkLabel(
            recommendation,
            text="Evaluate excess moisture management.",
            font=("Arial", 14),
            text_color="#F59E0B"
        ).pack(pady=(5, 15))

        ctk.CTkButton(
            self.content,
            text="OPEN MANUAL SIMULATION",
            height=45,
            font=("Arial", 15, "bold"),
            command=self.show_simulation
        ).pack(padx=20, pady=15, fill="x")

    def create_stat_card(
        self,
        parent,
        title,
        value,
        color,
        column
    ):

        card = ctk.CTkFrame(
            parent,
            fg_color="#17232D",
            corner_radius=15
        )

        card.grid(
            row=0,
            column=column,
            padx=5,
            pady=5,
            sticky="nsew"
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 14)
        ).pack(pady=(15, 5))

        ctk.CTkLabel(
            card,
            text=value,
            font=("Arial", 25, "bold"),
            text_color=color
        ).pack(pady=(5, 15))

    # =====================================
    # MANUAL SIMULATION
    # =====================================

    def show_simulation(self):

        self.clear_content()

        self.create_header(
            "Manual Sensor Simulation",
            "Enter simulated sensor readings and run fuzzy logic."
        )

        main = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        main.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        main.grid_columnconfigure(0, weight=1)
        main.grid_columnconfigure(1, weight=1)

        # INPUT PANEL
        input_panel = ctk.CTkFrame(
            main,
            fg_color="#17232D",
            corner_radius=15
        )

        input_panel.grid(
            row=0,
            column=0,
            padx=10,
            pady=10,
            sticky="nsew"
        )

        ctk.CTkLabel(
            input_panel,
            text="SENSOR INPUTS",
            font=("Arial", 20, "bold")
        ).pack(pady=20)

        self.temp_entry = self.create_input(
            input_panel,
            "Temperature (°C)",
            "38.5"
        )

        self.moisture_entry = self.create_input(
            input_panel,
            "Moisture (%)",
            "82"
        )

        self.solar_entry = self.create_input(
            input_panel,
            "Solar Voltage (V)",
            "12.8"
        )

        self.battery_entry = self.create_input(
            input_panel,
            "Battery (%)",
            "78"
        )

        ctk.CTkButton(
            input_panel,
            text="RUN FUZZY LOGIC",
            height=50,
            font=("Arial", 16, "bold"),
            fg_color="#0F766E",
            hover_color="#115E59",
            command=self.run_simulation
        ).pack(
            fill="x",
            padx=20,
            pady=(25, 10)
        )

        ctk.CTkButton(
            input_panel,
            text="RESET INPUTS",
            command=self.reset_inputs
        ).pack(
            fill="x",
            padx=20,
            pady=(5, 20)
        )

        # OUTPUT PANEL
        self.result_panel = ctk.CTkFrame(
            main,
            fg_color="#17232D",
            corner_radius=15
        )

        self.result_panel.grid(
            row=0,
            column=1,
            padx=10,
            pady=10,
            sticky="nsew"
        )

        ctk.CTkLabel(
            self.result_panel,
            text="FUZZY RESULT",
            font=("Arial", 20, "bold")
        ).pack(pady=20)

        self.result_output = ctk.CTkLabel(
            self.result_panel,
            text="Waiting for simulation...",
            font=("Arial", 16),
            wraplength=450
        )

        self.result_output.pack(
            padx=20,
            pady=20
        )

    def create_input(self, parent, label, default):

        ctk.CTkLabel(
            parent,
            text=label,
            font=("Arial", 14),
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(10, 5)
        )

        entry = ctk.CTkEntry(
            parent,
            height=40,
            font=("Arial", 15)
        )

        entry.pack(
            fill="x",
            padx=20,
            pady=5
        )

        entry.insert(0, default)

        return entry

    def reset_inputs(self):

        self.temp_entry.delete(0, "end")
        self.temp_entry.insert(0, "35")

        self.moisture_entry.delete(0, "end")
        self.moisture_entry.insert(0, "55")

        self.solar_entry.delete(0, "end")
        self.solar_entry.insert(0, "12.0")

        self.battery_entry.delete(0, "end")
        self.battery_entry.insert(0, "80")

        self.result_output.configure(
            text="Waiting for simulation..."
        )

    def run_simulation(self):

        try:

            temp = float(self.temp_entry.get())
            moisture = float(self.moisture_entry.get())
            solar_voltage = float(self.solar_entry.get())
            battery = float(self.battery_entry.get())

        except ValueError:

            messagebox.showerror(
                "Invalid Input",
                "Please enter valid numeric sensor values."
            )

            return

        errors = validate_inputs(
            temp,
            moisture,
            solar_voltage,
            battery
        )

        if errors:

            messagebox.showerror(
                "Input Validation",
                "\n".join(errors)
            )

            return

        result = fuzzy_controller(
            temp,
            moisture
        )

        self.current_result = result

        save_simulation(
            result,
            solar_voltage,
            battery
        )

        self.display_result(
            result,
            solar_voltage,
            battery
        )

    def display_result(
        self,
        result,
        solar_voltage,
        battery
    ):

        output = result["ventilation"]

        rules = result["rules"]

        active_rules = [
            rule for rule in rules
            if rule["activation"] > 0
        ]

        rule_text = "\n".join(
            f'{rule["name"]}: {rule["activation"]:.3f}'
            for rule in active_rules
        )

        text = (
            f'Temperature: {result["temperature"]:.2f} °C\n'
            f'Moisture: {result["moisture"]:.2f}%\n\n'
            f'Ventilation: {output:.2f}%\n'
            f'{result["ventilation_action"]}\n\n'
            f'{result["moisture_action"]}\n'
            f'{result["moisture_detail"]}\n\n'
            f'Solar Voltage: {solar_voltage:.2f} V\n'
            f'Battery: {battery:.2f}%\n\n'
            f'ACTIVE RULES:\n{rule_text}'
        )

        self.result_output.configure(
            text=text,
            text_color="#3BDB9B"
        )

    # =====================================
    # HISTORY & GRAPHS
    # =====================================

    def show_history(self):

        self.clear_content()

        self.create_header(
            "Simulation History & Graphs",
            "Review saved manual simulations."
        )

        records = get_history()

        # Table
        table_frame = ctk.CTkFrame(
            self.content,
            fg_color="#17232D",
            corner_radius=15
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        columns = (
            "Timestamp",
            "Temperature",
            "Moisture",
            "Ventilation",
            "Action"
        )

        tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=12
        )

        for column in columns:

            tree.heading(
                column,
                text=column
            )

            tree.column(
                column,
                width=150,
                anchor="center"
            )

        tree.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        for record in records[-100:]:

            tree.insert(
                "",
                "end",
                values=(
                    record.get("Timestamp", ""),
                    record.get("Temperature", ""),
                    record.get("Moisture", ""),
                    record.get("Ventilation Output", ""),
                    record.get("Ventilation Action", "")
                )
            )

        # Graph
        graph_frame = ctk.CTkFrame(
            self.content,
            fg_color="#17232D",
            corner_radius=15
        )

        graph_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        if records:

            temps = [
                float(r["Temperature"])
                for r in records
            ]

            moistures = [
                float(r["Moisture"])
                for r in records
            ]

            vents = [
                float(r["Ventilation Output"])
                for r in records
            ]

            fig = Figure(
                figsize=(8, 3.5),
                dpi=100
            )

            ax = fig.add_subplot(111)

            ax.plot(
                temps,
                label="Temperature (°C)",
                marker="o"
            )

            ax.plot(
                moistures,
                label="Moisture (%)",
                marker="o"
            )

            ax.plot(
                vents,
                label="Ventilation (%)",
                marker="o"
            )

            ax.set_title("Simulation Trends")
            ax.set_xlabel("Simulation Number")
            ax.set_ylabel("Value")
            ax.legend()
            ax.grid(True)

            fig.tight_layout()

            canvas = FigureCanvasTkAgg(
                fig,
                master=graph_frame
            )

            canvas.draw()

            canvas.get_tk_widget().pack(
                fill="both",
                expand=True,
                padx=10,
                pady=10
            )

        else:

            ctk.CTkLabel(
                graph_frame,
                text="No simulation records yet. Run a simulation first.",
                font=("Arial", 16)
            ).pack(pady=30)

        # Buttons
        button_frame = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        button_frame.pack(
            fill="x",
            padx=20,
            pady=10
        )

        ctk.CTkButton(
            button_frame,
            text="REFRESH HISTORY",
            command=self.show_history
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            button_frame,
            text="CLEAR HISTORY",
            fg_color="#991B1B",
            hover_color="#7F1D1D",
            command=self.confirm_clear_history
        ).pack(
            side="right",
            padx=5
        )

    def confirm_clear_history(self):

        if messagebox.askyesno(
            "Clear History",
            "Delete all simulation records?"
        ):

            clear_history()
            self.show_history()
            messagebox.showinfo(
                "History",
                "Simulation history cleared."
            )
