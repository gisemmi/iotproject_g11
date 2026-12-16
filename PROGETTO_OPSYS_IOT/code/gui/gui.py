import threading
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
import matplotlib.pyplot as plt # type: ignore[reportMissingModuleSource]
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg # type: ignore[reportMissingModuleSource]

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