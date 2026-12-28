import tkinter as tk
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

import functionalities as funcs



if __name__ == "__main__":

    global_land_temps_country = pd.read_csv("../../dataset/GlobalLandTemperaturesByCountry.csv")
    global_land_temps_city = pd.read_csv("../../dataset/GlobalLandTemperaturesByCity.csv")
    n_of_fires = pd.read_csv("../../dataset/forest-fires-n-of-fires.csv", sep=";")
    burnt_areas = pd.read_csv("../../dataset/forest-fires-burntarea.csv", sep=";")
    c = "Italy"
    m = "MAX"
    y = 2002

    
    funcs.report_generator(c, y, global_land_temps_country, n_of_fires, burnt_areas)

