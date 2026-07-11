import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="COVID-19 India Impact Analysis", layout="wide")

@st.cache_data
def load_data():
    national_timeline = pd.read_parquet('national_timeline_cleaned.parquet')
    national_timeline = national_timeline[national_timeline['daily_cases'].notna()]
    # Cap at end of 2022 — matches project scope (Wave 3 + immediate aftermath).
    # Data past this point is sparse/near-zero as active surveillance wound down,
    # and isn't part of this project's analysis window.
    national_timeline = national_timeline[national_timeline['date'] <= '2022-12-31']
    return national_timeline

national_timeline = load_data()

st.title("COVID-19 India Impact Analysis")
st.markdown("An overview of India's COVID-19 trajectory across three waves (2020–2022).")

# KPI cards
total_cases = national_timeline['total_cases'].max()
total_deaths = national_timeline['total_deaths'].max()
overall_cfr = total_deaths / total_cases * 100

col1, col2, col3 = st.columns(3)
col1.metric("Total Confirmed Cases", f"{total_cases:,.0f}")
col2.metric("Total Deaths", f"{total_deaths:,.0f}")
col3.metric("Overall Case Fatality Rate", f"{overall_cfr:.2f}%")

# National timeline chart
st.subheader("National Daily Cases and Deaths")
fig = go.Figure()
fig.add_trace(go.Scatter(x=national_timeline['date'], y=national_timeline['daily_cases'],
                          name='Daily Cases', line=dict(color='steelblue')))
fig.add_trace(go.Scatter(x=national_timeline['date'], y=national_timeline['daily_deaths'],
                          name='Daily Deaths', yaxis='y2', line=dict(color='firebrick')))

fig.update_layout(
    yaxis=dict(title='Daily Cases'),
    yaxis2=dict(title='Daily Deaths', overlaying='y', side='right'),
    hovermode='x unified',
    height=500
)
st.plotly_chart(fig, use_container_width=True)

st.info("Use the sidebar to explore State Comparison, Wave Analysis, Vaccination Rollout, and Policy Overlay.")