import threading
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
import matplotlib.pyplot as plt  # type: ignore[reportMissingModuleSource]
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # type: ignore[reportMissingModuleSource]

import funzioni_mock as funcs #attualmente il programma usa le funzioni mock
                              #appena sono pronte le funzioni vere e proprie basta
                              #cambiare questa riga con: import functionalities as funcs


# 2. Mappatura Nomi Paesi -> Codici ISO (per i grafici EFFIS)
ID_TO_COUNTRIES = {
    "Portugal": "PRT", "Spain": "ESP", "France": "FRA", "Italy": "ITA",
    "Greece": "GRC", "Algeria": "DZA", "Austria": "AUT", "Bulgaria": "BGR",
    "Croatia": "HRV", "Cyprus": "CYP", "Czech Republic": "CZE", "Estonia": "EST",
    "Finland": "FIN", "Germany": "DEU", "Hungary": "HUN", "Latvia": "LVA",
    "Lebanon": "LBN", "Lithuania": "LTU", "Morocco": "MAR",
    "Netherlands (Europe)": "NLD", "Macedonia": "MKD", "Norway": "NOR",
    "Poland": "POL", "Romania": "ROU", "Serbia": "SRB", "Slovakia": "SVK",
    "Slovenia": "SVN", "Sweden": "SWE", "Switzerland": "CHE", "Turkey": "TUR",
    "Ukraine": "UKR"
}

class ClimateFireApp:
    def __init__(self, root: tk.Tk, datasets: dict | None = None):
        self.root = root
        self.root.title("Analisi Evoluzione Temperature e Incendi Boschivi - Gruppo G-11")
        self.root.geometry("1120x720")
        self.root.minsize(950, 620)

        self.datasets = datasets or {}
        self.df_temps_country = self.datasets.get("temps_country")
        self.df_temps_city = self.datasets.get("temps_city")
        self.df_nfires = self.datasets.get("n_fires")
        self.df_burntareas = self.datasets.get("burnt_areas")

        self.current_canvas = None
        self.current_fig = None

        if self.df_nfires is not None and "Year" in self.df_nfires.columns:
            self.anni_disponibili = sorted(
                self.df_nfires["Year"].dropna().astype(int).unique().tolist()
            )
        else:
            self.anni_disponibili = list(range(1980, 2024))

        self.nazioni_disponibili = sorted(ID_TO_COUNTRIES.keys())

        self._setup_styles()
        self._build_layout()

    # --- Stili e colori ---
    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        self.bg_header = "#1b2836"
        self.bg_sidebar = "#243447"
        self.bg_main = "#f0f2f5"

        style.configure("Sidebar.TFrame", background=self.bg_sidebar)
        style.configure(
            "Sidebar.TLabel",
            background=self.bg_sidebar,
            foreground="#e2e8f0",
            font=("Segoe UI", 10),
        )
        style.configure(
            "SidebarHeader.TLabel",
            background=self.bg_sidebar,
            foreground="#90cdf4",
            font=("Segoe UI", 9, "bold"),
        )
        style.configure(
            "Sidebar.TRadiobutton",
            background=self.bg_sidebar,
            foreground="#ffffff",
            font=("Segoe UI", 9, "bold"),
        )
        style.map("Sidebar.TRadiobutton", background=[("active", self.bg_sidebar)])

        style.configure("Action.TButton", font=("Segoe UI", 10), padding=6)
        style.configure(
            "AI.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=8,
            background="#5a4fcf",
            foreground="white",
        )
        style.map(
            "AI.TButton",
            background=[("active", "#4338ca"), ("disabled", "#94a3b8")],
        )

    def _build_layout(self):
        header = tk.Frame(self.root, bg=self.bg_header, height=52)
        header.pack(side="top", fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="ANALISI EVOLUZIONE TEMPERATURE E INCENDI BOSCHIVI (1750 - OGGI)",
            bg=self.bg_header,
            fg="white",
            font=("Segoe UI", 13, "bold"),
        ).pack(side="left", padx=20)

        mode_badge = "MODALITÀ TEST (MOCK)" if USE_MOCK else "DATI REALI ATTIVI"
        badge_color = "#d69e2e" if USE_MOCK else "#38a169"
        tk.Label(
            header,
            text=f" {mode_badge} ",
            bg=badge_color,
            fg="white",
            font=("Segoe UI", 9, "bold"),
        ).pack(side="right", padx=20)

        self.status_var = tk.StringVar(value="Pronto.")
        status_bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            bd=1,
            relief="sunken",
            anchor="w",
            bg="#e2e8f0",
            fg="#1a202c",
            font=("Segoe UI", 9),
            padx=10,
            pady=3,
        )
        status_bar.pack(side="bottom", fill="x")

        sidebar = ttk.Frame(self.root, style="Sidebar.TFrame", padding=16, width=280)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ttk.Label(sidebar, text="PARAMETRI & FILTRI", style="SidebarHeader.TLabel").pack(
            anchor="w", pady=(0, 8)
        )

        ttk.Label(sidebar, text="Nazione (Country):", style="Sidebar.TLabel").pack(anchor="w")
        self.combo_country = ttk.Combobox(
            sidebar, values=self.nazioni_disponibili, state="readonly", font=("Segoe UI", 10)
        )
        self.combo_country.set("Italy")
        self.combo_country.pack(fill="x", pady=(2, 12))

        ttk.Label(sidebar, text="Anno (Year):", style="Sidebar.TLabel").pack(anchor="w")
        self.combo_year = ttk.Combobox(
            sidebar, values=self.anni_disponibili, state="readonly", font=("Segoe UI", 10)
        )
        if self.anni_disponibili:
            self.combo_year.set(2002 if 2002 in self.anni_disponibili else self.anni_disponibili[0])
        self.combo_year.pack(fill="x", pady=(2, 12))

        ttk.Label(sidebar, text="Modalità Temperatura:", style="Sidebar.TLabel").pack(anchor="w")
        self.mode_var = tk.StringVar(value="MAX")
        mode_frame = ttk.Frame(sidebar, style="Sidebar.TFrame")
        mode_frame.pack(fill="x", pady=(4, 16))
        for m in ["MAX", "AVG", "MIN"]:
            ttk.Radiobutton(
                mode_frame,
                text=m,
                value=m,
                variable=self.mode_var,
                style="Sidebar.TRadiobutton",
            ).pack(side="left", expand=True)

        ttk.Separator(sidebar, orient="horizontal").pack(fill="x", pady=8)
        ttk.Label(sidebar, text="ANALISI STATISTICA (GRAFICI)", style="SidebarHeader.TLabel").pack(
            anchor="w", pady=(4, 8)
        )

        self.btn_temp = ttk.Button(
            sidebar,
            text="Evoluzione Temperature",
            style="Action.TButton",
            command=self.run_year_temperatures,
        )
        self.btn_temp.pack(fill="x", pady=4)

        self.btn_cities = ttk.Button(
            sidebar,
            text="Città sopra media nazionale",
            style="Action.TButton",
            command=self.run_cities_avgtemp,
        )
        self.btn_cities.pack(fill="x", pady=4)

        self.btn_fires = ttk.Button(
            sidebar,
            text="Numero Incendi (EFFIS)",
            style="Action.TButton",
            command=self.run_n_fires,
        )
        self.btn_fires.pack(fill="x", pady=4)

        self.btn_burnt = ttk.Button(
            sidebar,
            text="Aree Incendiate (EFFIS)",
            style="Action.TButton",
            command=self.run_burnt_areas,
        )
        self.btn_burnt.pack(fill="x", pady=4)

        ttk.Separator(sidebar, orient="horizontal").pack(fill="x", pady=14)
        ttk.Label(sidebar, text="INTEGRAZIONE AI", style="SidebarHeader.TLabel").pack(
            anchor="w", pady=(0, 8)
        )

        self.btn_report = ttk.Button(
            sidebar,
            text="Genera Report Gemini AI",
            style="AI.TButton",
            command=self.run_report_generator,
        )
        self.btn_report.pack(fill="x", pady=4)

        main_area = tk.Frame(self.root, bg=self.bg_main, padx=15, pady=15)
        main_area.pack(side="right", fill="both", expand=True)

        self.chart_container = tk.LabelFrame(
            main_area,
            text=" Visualizzazione Grafica ",
            bg="white",
            fg="#1a202c",
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=8,
        )
        self.chart_container.pack(side="top", fill="both", expand=True, pady=(0, 12))

        report_container = tk.LabelFrame(
            main_area,
            text=" Report Comparativo Gemini AI ",
            bg="white",
            fg="#1a202c",
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=8,
        )
        report_container.pack(side="bottom", fill="both", expand=True)

        self.report_box = ScrolledText(
            report_container,
            wrap="word",
            font=("Segoe UI", 10),
            height=9,
            bg="#fafafa",
            fg="#1a202c",
            relief="flat",
        )
        self.report_box.pack(fill="both", expand=True)
        self.report_box.insert(
            tk.END,
            "Seleziona Nazione e Anno a sinistra, poi clicca su 'Genera Report Gemini AI' "
            "per ottenere l'analisi comparativa tra temperature mensili e incendi.",
        )

    # --- Funzione per ottenere i parametri selezionati ---
    def _get_selected_params(self) -> tuple[str, int, str]:
        country = self.combo_country.get()
        year_str = self.combo_year.get()
        mode = self.mode_var.get()

        if not country or not year_str:
            raise ValueError("Seleziona sia una nazione sia un anno.")
        return country, int(year_str), mode

    # --- Funzione di visualizzazione dei grafici ---
    def _display_figure(self, fig):
        if fig is None:
            raise ValueError(
                "La funzione di plot non ha restituito alcuna figura Matplotlib "
                "(verifica che termini con 'return fig')."
            )

        if self.current_canvas is not None:
            self.current_canvas.get_tk_widget().destroy()
            self.current_canvas = None

        if self.current_fig is not None:
            plt.close(self.current_fig)
            self.current_fig = None

        self.current_fig = fig
        self.current_canvas = FigureCanvasTkAgg(fig, master=self.chart_container)
        self.current_canvas.draw()
        self.current_canvas.get_tk_widget().pack(fill="both", expand=True)

    # --- Funzione di generazione grafico temperature ---
    def run_year_temperatures(self):
        try:
            country, _, mode = self._get_selected_params()
            fig = funcs.year_temperatures_plot(country, mode, dataset=self.df_temps_country)
            self._display_figure(fig)
            self.status_var.set(f"Visualizzazione: Temperature {country} ({mode}).")
        except Exception as exc:
            messagebox.showerror("Errore grafico temperature", str(exc))
            self.status_var.set("Errore durante la generazione del grafico temperature.")

    # --- Funzione di generazione grafico città sopra media nazionale ---
    def run_cities_avgtemp(self):
        try:
            country, year, _ = self._get_selected_params()
            fig = funcs.cities_avgtemp_plot(country, year, dataset=self.df_temps_city)
            self._display_figure(fig)
            self.status_var.set(f"Visualizzazione: Città sopra media ({country} - {year}).")
        except Exception as exc:
            messagebox.showerror("Errore grafico città", str(exc))
            self.status_var.set("Errore durante la generazione del grafico città.")

    # --- Funzione di generazione grafico numero incendi ---
    def run_n_fires(self):
        try:
            country, _, _ = self._get_selected_params()
            country_iso = ID_TO_COUNTRIES.get(country)
            if not country_iso:
                raise ValueError(f"Codice ISO non trovato per '{country}'.")

            fig = funcs.n_fires_plot(country_iso, dataset=self.df_nfires)
            self._display_figure(fig)
            self.status_var.set(f"Visualizzazione: Numero incendi ({country} - {country_iso}).")
        except Exception as exc:
            messagebox.showerror("Errore grafico incendi", str(exc))
            self.status_var.set("Errore durante la generazione del grafico incendi.")

    # --- Funzione di generazione grafico aree incendiate ---
    def run_burnt_areas(self):
        try:
            country, _, _ = self._get_selected_params()
            country_iso = ID_TO_COUNTRIES.get(country)
            if not country_iso:
                raise ValueError(f"Codice ISO non trovato per '{country}'.")

            fig = funcs.burnt_areas_plot(country_iso, dataset=self.df_burntareas)
            self._display_figure(fig)
            self.status_var.set(f"Visualizzazione: Aree incendiate ({country} - {country_iso}).")
        except Exception as exc:
            messagebox.showerror("Errore grafico aree incendiate", str(exc))
            self.status_var.set("Errore durante la generazione del grafico aree incendiate.")

    # --- Funzione di generazione report AI ---
    def run_report_generator(self):
        try:
            country, year, _ = self._get_selected_params()
        except Exception as exc:
            messagebox.showerror("Parametri non validi", str(exc))
            return

        self.btn_report.config(state="disabled")
        self.status_var.set(f"Generazione report AI per {country} ({year}) in corso...")
        self.report_box.delete("1.0", tk.END)
        self.report_box.insert(tk.END, f"Elaborazione report per {country} ({year}) in corso...")

        # Funzione per aggiornare l'interfaccia utente dopo la generazione del report
        def update_ui(text: str, status: str, is_error: bool = False):
            self.report_box.delete("1.0", tk.END)
            self.report_box.insert(tk.END, text)
            self.btn_report.config(state="normal")
            self.status_var.set(status)
            if is_error:
                messagebox.showerror("Errore Report AI", text)

        # Funzione worker per eseguire la generazione del report in un thread separato
        def worker():
            try:
                report_text = funcs.report_generator(
                    country,
                    year,
                    dataset_temps_country=self.df_temps_country,
                    dataset_nfires=self.df_nfires,
                    dataset_burntareas=self.df_burntareas,
                )
                self.root.after(
                    0, update_ui, report_text, f"Report AI completato per {country} ({year})."
                )
            except Exception as exc:
                self.root.after(
                    0,
                    update_ui,
                    f"Errore durante la generazione del report:\n{exc}",
                    "Errore durante la generazione del report AI.",
                    True,
                )

        threading.Thread(target=worker, daemon=True).start()


def avvia_gui(datasets: dict | None = None):
    root = tk.Tk()
    ClimateFireApp(root, datasets=datasets)

    def on_close():
        plt.close("all")  # Chiude tutte le figure Matplotlib in memoria
        root.quit()       # Ferma il mainloop() di Tkinter
        root.destroy()    # Chiude definitivamente la finestra

    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()


if __name__ == "__main__":
    avvia_gui()