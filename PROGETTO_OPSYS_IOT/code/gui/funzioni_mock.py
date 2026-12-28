import matplotlib.pyplot as plt  # type: ignore[reportMissingModuleSource]

def year_temperatures_plot(country: str, mode: str, dataset=None):
    fig, ax = plt.subplots(figsize=(8, 3.8), dpi=100)
    years = [1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020]
    offset = {"MAX": 10.0, "AVG": 0.0, "MIN": -8.0}.get(mode.upper(), 0.0)
    temps = [14.1 + offset, 14.3 + offset, 14.6 + offset, 14.5 + offset,
             15.0 + offset, 15.2 + offset, 15.4 + offset, 15.8 + offset, 16.1 + offset]

    ax.plot(years, temps, marker="o", color="#1f77b4", linewidth=2)
    ax.set_xlabel("Anno")
    ax.set_ylabel(f"Temperatura ({mode.upper()}) °C")
    ax.set_title(f"[MOCK] Evoluzione temperatura {country} ({mode.upper()})")
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.tight_layout()
    return fig


def cities_avgtemp_plot(country: str, year: int, dataset=None):
    fig, ax = plt.subplots(figsize=(8, 3.8), dpi=100)
    cities = ["Roma", "Milano", "Napoli", "Torino", "Palermo", "Bologna", "Firenze"]
    temps = [31.2, 29.5, 32.8, 28.4, 34.1, 30.6, 31.9]
    avg_temp = sum(temps) / len(temps)

    ax.scatter(cities, temps, color="steelblue", s=70, zorder=3)
    ax.axhline(avg_temp, color="crimson", linewidth=1.8, linestyle="--", label=f"Media: {avg_temp:.2f} °C")
    ax.set_xlabel("Città")
    ax.set_ylabel("Temperatura massima (°C)")
    ax.set_title(f"[MOCK] Città vs Media Nazionale ({country} - {year})")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.tight_layout()
    return fig


def n_fires_plot(country_iso: str, dataset=None):
    fig, ax = plt.subplots(figsize=(8, 3.8), dpi=100)
    years = [1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020]
    fires = [11963, 12931, 14477, 7378, 8595, 7951, 4884, 5442, 4865]

    ax.plot(years, fires, marker="s", color="#d9534f", linewidth=2)
    ax.set_xlabel("Anno")
    ax.set_ylabel("Numero di incendi")
    ax.set_title(f"[MOCK] Evoluzione numero di incendi ({country_iso})")
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.tight_layout()
    return fig


def burnt_areas_plot(country_iso: str, dataset=None):
    fig, ax = plt.subplots(figsize=(8, 3.8), dpi=100)
    years = [1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020]
    areas = [143919, 190640, 195319, 48884, 114648, 47575, 46537, 41511, 55656]

    ax.plot(years, areas, marker="^", color="#f0ad4e", linewidth=2)
    ax.set_xlabel("Anno")
    ax.set_ylabel("Aree incendiate (ettari)")
    ax.set_title(f"[MOCK] Evoluzione aree incendiate ({country_iso})")
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.tight_layout()
    return fig


def report_generator(country: str, year: int, dataset_temps_country=None,
                     dataset_nfires=None, dataset_burntareas=None):
    return (
        f"ANALISI CLIMATICA E INCENDI — {country.upper()} ({year}) [MODALITÀ TEST]\n"
        f"{'-' * 65}\n"
        f"• Correlazione Temperatura / Incendi:\n"
        f"  Nel {year} in {country}, i picchi termici estivi (giugno-agosto) mostrano "
        f"una stretta corrispondenza con l'aumento degli eventi incendiari.\n\n"
        f"• Sintesi Dati Rilevati:\n"
        f"  - Temperatura media massima estiva: +1.4°C rispetto alla media storica.\n"
        f"  - Concentrazione degli ettari bruciati: oltre il 70% nei mesi più caldi.\n\n"
        f"• Nota Tecnica:\n"
        f"  Questo testo è generato da mock_functionalities.py. Una volta collegato "
        f"functionalities.py, qui comparirà l'analisi reale di Gemini."
    )