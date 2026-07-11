import streamlit as st
import pandas as pd
import json
import plotly.express as px

st.set_page_config(page_title="State Comparison", layout="wide")
st.title("State-wise COVID-19 Severity")

@st.cache_data
def load_data():
    state_master = pd.read_parquet('state_master_cleaned.parquet')
    with open('india.json') as f:
        geojson = json.load(f)
    return state_master, geojson

state_master, geojson = load_data()

# Aggregate to one row per state — same logic as your Week 2 EDA
state_totals = (
    state_master
    .groupby('State')
    .agg(
        total_confirmed=('Confirmed', 'max'),
        total_deceased=('Deceased', 'max'),
        population=('Population', 'first'),
    )
    .reset_index()
)
state_totals['cases_per_million'] = state_totals['total_confirmed'] / state_totals['population'] * 1_000_000
state_totals['deaths_per_million'] = state_totals['total_deceased'] / state_totals['population'] * 1_000_000

# Let the user pick which metric to view on the map
metric = st.radio("Metric", ["Cases per Million", "Deaths per Million"], horizontal=True)
metric_col = 'cases_per_million' if metric == "Cases per Million" else 'deaths_per_million'

fig = px.choropleth(
    state_totals,
    geojson=geojson,
    featureidkey='properties.st_nm',
    locations='State',
    color=metric_col,
    color_continuous_scale='Reds',
    hover_name='State',
    hover_data={metric_col: ':.1f'},
)
fig.update_geos(fitbounds="locations", visible=False)
fig.update_layout(height=600, margin={"r":0,"t":0,"l":0,"b":0})

st.plotly_chart(fig, use_container_width=True)

st.subheader("Full State Ranking")
ranking = state_totals.sort_values(metric_col, ascending=False)[
    ['State', 'total_confirmed', 'total_deceased', 'cases_per_million', 'deaths_per_million']
]
st.dataframe(ranking, use_container_width=True, hide_index=True)

st.caption("Data covers Jan 2020 – Oct 2021 (Wave 1 + Wave 2). State-level Wave 3 data is not available — see project README for details.")