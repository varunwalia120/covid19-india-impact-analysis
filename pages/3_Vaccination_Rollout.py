import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="Vaccination Rollout", layout="wide")
st.title("Vaccination Rollout")

@st.cache_data
def load_data():
    state_master = pd.read_parquet('state_master_cleaned.parquet')
    return state_master

state_master = load_data()

all_states = sorted(state_master['State'].unique())
default_states = ['Maharashtra', 'Kerala', 'Delhi', 'Uttar Pradesh', 'Bihar']
selected_states = st.multiselect("Select states to compare", all_states, default=default_states)

# --- Cumulative doses over time ---
st.subheader("Cumulative Doses Administered")
fig1 = go.Figure()
for state in selected_states:
    state_data = state_master[state_master['State'] == state].sort_values('date')
    fig1.add_trace(go.Scatter(x=state_data['date'], y=state_data['Total Doses Administered'],
                               name=state, mode='lines'))
fig1.update_layout(xaxis_title='Date', yaxis_title='Total Doses Administered', height=450, hovermode='x unified')
st.plotly_chart(fig1, use_container_width=True)

# --- Dose 1 vs Dose 2 gap ---
st.subheader("Dose 1 / Dose 2 Coverage Gap")
fig2 = go.Figure()
for state in selected_states:
    state_data = state_master[state_master['State'] == state].sort_values('date')
    gap = state_data['First Dose Administered'] - state_data['Second Dose Administered']
    fig2.add_trace(go.Scatter(x=state_data['date'], y=gap, name=state, mode='lines'))
fig2.update_layout(xaxis_title='Date', yaxis_title='People awaiting 2nd dose', height=450, hovermode='x unified')
st.plotly_chart(fig2, use_container_width=True)

# --- Per-capita coverage ranking, all states ---
st.subheader("Vaccination Coverage as % of Population (as of Oct 2021)")
latest_date = state_master['date'].max()
latest = state_master[state_master['date'] == latest_date].copy()
latest['pct_dose1'] = latest['First Dose Administered'] / latest['Population'] * 100
latest['pct_dose2'] = latest['Second Dose Administered'] / latest['Population'] * 100

ranking = latest[['State', 'pct_dose1', 'pct_dose2']].sort_values('pct_dose1', ascending=False)
st.dataframe(ranking.round(1), use_container_width=True, hide_index=True)

st.warning(
    "Some states/UTs show coverage exceeding 100% of total population (e.g. Dadra & Nagar Haveli "
    "and Daman & Diu, Lakshadweep, Sikkim, Goa). This is a genuine, documented data characteristic — "
    "official '100% coverage' milestones were measured against the eligible 18+ population, not total "
    "population, and migrant/tourist vaccinations were recorded at the administering state. "
    "See project README for details."
)

st.caption("Vaccination data covers Jan 2021 – Oct 2021 only, per the project's data limitations.")