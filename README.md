# Berlin Rent Estimator

Predicting the rent per m² of flats in Berlin with machine learning.

**Student:** Emre Furkan Gul  
**Student ID:** GH1050850  
**Module:** M516 Business Project in Big Data & AI, GISMA University of Applied Sciences  

**Live app:** https://berlin-rent-estimator.streamlit.app/  
**Video demo:** https://www.youtube.com/watch?v=jqqPXWJlBuk  

## Project overview

Rents in Berlin differ a lot between districts and between flats. This project builds a model that estimates the base rent (Kaltmiete) of a flat from its details and its location. The goal is to give landlords, tenants or a real estate company a quick first price estimate, or to check if a listing is clearly too expensive or too cheap.

**Data**
- 10,275 Berlin rental listings from ImmoScout24, collected on four dates between September 2018 and February 2020
- Official population data for the 12 Berlin districts (population, growth and share of people living inside the S-Bahn ring)

**Approach**
1. Clean the data and remove columns that are calculated from the rent (data leakage)
2. Map the old district names to the 12 current districts and add the population data
3. Split the data by time: train on the three older dates, test on February 2020
4. Compare two simple baselines with linear regression and LightGBM
5. Analyse where the model makes large errors
6. Build a Streamlit app that uses the final model

## Results

Results on the test data (February 2020). MAE is the average error in €/m², lower is better.

| Model | MAE (€/m²) |
|---|---|
| Overall median | 4.37 |
| Neighbourhood median (baseline) | 3.35 |
| Linear regression | 2.67 |
| **LightGBM** | **2.32** |

![Model comparison](reports/figures/model_comparison.png)

- LightGBM is 31% better than the neighbourhood median.
- For a typical flat, the predicted monthly rent is about 111 € away from the real rent. For 72% of the flats the error is under 200 €.
- The most important feature is the share of people living inside the S-Bahn ring, followed by living space and construction year.
- The model is less exact in central districts like Mitte and Charlottenburg-Wilmersdorf.

## Repository structure

```
berlin-rent-prediction/
├── app.py                     # Streamlit app
├── requirements.txt           # Python packages for the app
├── data/
│   ├── raw/                   # berlin_population.csv (immo_data.csv is not included, see below)
│   └── processed/             # berlin_clean.csv, created by notebook 1
├── notebooks/
│   ├── 01_data_exploration.ipynb   # cleaning, district mapping, population data, plots
│   └── 02_modelling.ipynb          # baselines, models, evaluation, error analysis
├── models/                    # trained model and helper files used by the app
└── reports/figures/           # plots used in the report
```

## Data sources

- CorrieBar (2020). *Apartment rental offers in Germany*. Kaggle. https://www.kaggle.com/datasets/corrieaar/apartment-rental-offers-in-germany
- Abgeordnetenhaus Berlin (2019). *Schriftliche Anfrage 18/20253*. Data: Amt für Statistik Berlin-Brandenburg. [https://pardok.parlament-berlin.de/star](https://pardok.parlament-berlin.de/starweb/adis/citat/VT/18/SchrAnfr/s18-20253.pdf)
