import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from google import genai
from google.genai import types
import prvt



def year_temperatures_plot(country : str, mode : str, dataset : pd.DataFrame):
    #Filtro per la nazione assegnata
    country_temps = dataset[dataset["Country"] == country].dropna()
    # Asse x: Anni
    years = list(set(x.year for x in pd.to_datetime(country_temps["dt"]) if x.year >= 1980))
    avg_temps = []
    # Asse y: Massima temperatura ogni anno
    for y in years:
        mask = pd.to_datetime(country_temps["dt"]).dt.year == y
        temp_per_year = country_temps.loc[mask, "AverageTemperature"]
        if (mode.lower() == "max"):
            avg_temps.append(temp_per_year.max())
        elif (mode.lower() == "avg"):
            avg_temps.append(temp_per_year.mean())
        if (mode.lower() == "min"):
            avg_temps.append(temp_per_year.min())        
        
        
    # Plot risultati
    plt.plot(years, avg_temps)
    plt.xlabel("Anno")
    plt.ylabel("Temperatura media di picco")
    plt.title(f"Evoluzione temperatura {country}")
    plt.show()

def cities_avgtemp_plot(country : str, year : int, dataset : pd.DataFrame):
    country_year_temps = dataset[dataset["Country"] == country]
    country_year_temps = country_year_temps[pd.to_datetime(country_year_temps["dt"]).dt.year == year].dropna().copy()
    
    #Estrazione città e temperature massime per città
    cities_max_temps = country_year_temps[["City", "AverageTemperature"]].groupby(["City"]).max()
    #Temperatura media delle massime temperature per città
    avg_temp = cities_max_temps["AverageTemperature"].mean()

    #Estrazione città e temperature
    cities = country_year_temps["City"].drop_duplicates().to_list()
    avg_temps = cities_max_temps["AverageTemperature"].to_list()

    fig, ax = plt.subplots(figsize = (10,5))

    ax.scatter(
        cities,
        avg_temps,
        color="steelblue"
    )
    ax.axhline(
        avg_temp,
        color="crimson",
        linewidth=1.5,
        label=f"Media: {avg_temp}"
    )

    plt.xlabel("Città")
    plt.ylabel("Temperatura massima")
    plt.title(f"Città che hanno superato la temperatura media ({country}-{year}")
    plt.show()

def n_fires_plot(country : str, dataset : pd.DataFrame):
    country_fires = dataset[["Year", country]].dropna().copy()
    # Asse x: Anno
    years = country_fires["Year"].to_list()
    n_of_fires = country_fires[country].to_list()
    
    plt.plot(years, n_of_fires)
    plt.xlabel("Anno")
    plt.ylabel("Numero di incendi")
    plt.title(f"Evoluzione numero di incendi {country}")
    plt.show()

def burnt_areas_plot(country : str, dataset : pd.DataFrame):
    country_fires = dataset[["Year", country]].dropna().copy()
    # Asse x: Anno
    years = country_fires["Year"].to_list()
    burnt_areas = country_fires[country].to_list()
    
    plt.plot(years, burnt_areas)
    plt.xlabel("Anno")
    plt.ylabel("Aree incendiate")
    plt.title(f"Evoluzione aree incendiate {country}")
    plt.show()

def report_generator(country : str, year : int, dataset_temps_country : pd.DataFrame, dataset_nfires : pd.DataFrame, 
                     dataset_burntareas : pd.DataFrame):

    id_to_countries = { "Portugal": "PRT", "Spain": "ESP", "France": "FRA", "Italy": "ITA",
                        "Greece": "GRC", "Algeria": "DZA", "Austria": "AUT", "Bulgaria": "BGR",
                        "Croatia": "HRV", "Cyprus": "CYP", "Czech Republic": "CZE", "Estonia": "EST",
                        "Finland": "FIN", "Germany": "DEU", "Hungary": "HUN", "Latvia": "LVA",
                        "Lebanon": "LBN", "Lithuania": "LTU", "Morocco": "MAR", "Netherlands (Europe)": "NLD",
                        "Macedonia": "MKD", "Norway": "NOR", "Poland": "POL", "Romania": "ROU",
                        "Serbia": "SRB", "Slovakia": "SVK", "Slovenia": "SVN", "Sweden": "SWE",
                        "Switzerland": "CHE", "Turkey": "TUR", "Ukraine": "UKR"
                      }
    country_id = id_to_countries.get(country)     
    n_fires = int(dataset_nfires.loc[dataset_nfires["Year"] == year, country_id].iloc[0])
    burnt_area = int(dataset_burntareas.loc[dataset_burntareas["Year"] == year, country_id].iloc[0])

    country_temps = dataset_temps_country[dataset_temps_country["Country"] == country].dropna()
    temps_year = country_temps.loc[pd.to_datetime(country_temps["dt"]).dt.year == year, ["dt", "AverageTemperature"]]
    temps_year_str = ""
    for i in range (len(temps_year)):
        temps_year_str += f"{str(temps_year["dt"].iloc[i])} : {str(temps_year["AverageTemperature"].iloc[i])}\n"



    client = genai.Client(api_key=prvt.GEMINI_API_KEY)
    prompt = f"Generami un reportage sulla situazione degli incendi di un determinato paese in un determinato anno. Di seguito," \
    f"ti fornirò la nazione, l'anno e le temperature medie in quell' anno, oltre che il numero di incendi e la dimensione totale di aree incendiate. Spiegami se vi è una correlazione effettiva tra temperatura media rilevata, quantità di incendi e aree incendiate, parlami di eventuali" \
    f"incendi noti in quell' anno in quella nazione." \
    f"Anno: {year} | Nazione: {country} | Temperature medie: {temps_year_str} | Numero di incendi: {n_fires} | Dimensione aree incendiate (in ettari): {burnt_area}. Fammi anche un breve confronto rispetto ad alcuni reportage che hai già generato."
    
    response = client.models.generate_content(
    model = "gemini-3.5-flash-lite",
    contents = prompt)

    print(response.text)



    
      


    
        
        


        
    
    
    


    
    
