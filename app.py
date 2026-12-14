import json
import joblib
import pandas as pd
import streamlit as st

# load the model and the helper files
model = joblib.load('models/lgbm_model.pkl')

with open('models/features.json') as file:
    features = json.load(file)

lookup = pd.read_csv('models/neighbourhoods.csv')

# old district names, used to make the neighbourhood names easier to read
old_districts = ['Prenzlauer_Berg', 'Mitte', 'Tiergarten', 'Wedding', 'Friedrichshain', 'Kreuzberg',
                 'Pankow', 'Weißensee', 'Charlottenburg', 'Wilmersdorf', 'Spandau', 'Steglitz',
                 'Zehlendorf', 'Tempelhof', 'Schöneberg', 'Neukölln', 'Treptow', 'Köpenick',
                 'Marzahn', 'Hellersdorf', 'Lichtenberg', 'Hohenschönhausen', 'Reinickendorf']

# for example 'Adlershof_Treptow' becomes 'Adlershof (Treptow-Köpenick)'
neighbourhood_labels = {}
for i in range(len(lookup)):
    neighbourhood = lookup['neighbourhood'][i]
    district = lookup['district'][i]
    name = neighbourhood
    for old in old_districts:
        if neighbourhood.endswith('_' + old):
            name = neighbourhood[:-len(old) - 1]
            break
    label = name.replace('_', ' ') + ' (' + district + ')'
    neighbourhood_labels[label] = neighbourhood

# the condition options come from the feature names
conditions = []
for feature in features:
    if feature.startswith('condition_') and feature != 'condition_unknown':
        conditions.append(feature.replace('condition_', ''))

# page
st.title('Berlin Rent Estimator')
st.write('Enter the details of a flat in Berlin to get an estimate of its monthly base rent (Kaltmiete).')

label = st.selectbox('Neighbourhood', sorted(neighbourhood_labels.keys()))
living_space = st.number_input('Living space (m²)', min_value=15, max_value=300, value=70)
rooms = st.number_input('Number of rooms', min_value=1.0, max_value=10.0, value=2.0, step=0.5)
year = st.number_input('Year of construction', min_value=1800, max_value=2020, value=1978)
floor = st.number_input('Floor (0 = ground floor, -1 = basement)', min_value=-1, max_value=30, value=2)
condition = st.selectbox('Condition', conditions, index=conditions.index('well_kept'))
balcony = st.checkbox('Balcony')
kitchen = st.checkbox('Fitted kitchen')
lift = st.checkbox('Lift')

if st.button('Estimate rent'):
    neighbourhood = neighbourhood_labels[label]
    info = lookup[lookup['neighbourhood'] == neighbourhood].iloc[0]

    # start with 0 for every feature
    row = {}
    for feature in features:
        row[feature] = 0

    # values from the form
    row['livingSpace'] = living_space
    row['noRooms'] = rooms
    row['yearConstructed'] = year
    row['floor'] = floor
    row['balcony'] = int(balcony)
    row['hasKitchen'] = int(kitchen)
    row['lift'] = int(lift)
    row['newlyConst'] = int(year >= 2019)
    row['condition_' + condition] = 1

    # location values from the lookup table
    row['population_2018'] = info['population_2018']
    row['population_growth'] = info['population_growth']
    row['inner_ring_share'] = info['inner_ring_share']
    row['district_' + info['district']] = 1
    row['neighbourhood_' + neighbourhood] = 1

    # features that are not in the form get the most common value
    row['typeOfFlat_apartment'] = 1
    row['heatingType_central_heating'] = 1

    X = pd.DataFrame([row], columns=features)
    rent_per_sqm = model.predict(X)[0]
    monthly_rent = rent_per_sqm * living_space

    # typical error of the model on the test data: 2.32 €/m²
    low = (rent_per_sqm - 2.32) * living_space
    high = (rent_per_sqm + 2.32) * living_space

    st.subheader('Estimate')
    st.metric('Rent per m²', str(round(rent_per_sqm, 2)) + ' €')
    st.metric('Monthly base rent', str(round(monthly_rent)) + ' €')
    st.write('Typical range: ' + str(round(low)) + ' € to ' + str(round(high)) + ' €')

st.info('The estimates are based on ImmoScout24 listings from 2018 to 2020. '
        'They are less exact in central districts like Mitte and Charlottenburg-Wilmersdorf.')
