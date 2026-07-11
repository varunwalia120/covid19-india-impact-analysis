import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="Wave Analysis", layout="wide")
st.title("Wave-by-Wave Comparison")

@st.cache_data
def load_data():
    national_timeline = pd.read_parquet('national_timeline_cleaned.parquet')
    national_timeline = national_timeline[national_timeline['daily_cases'].notna()]
    national_timeline = national_timeline[national_timeline['date'] <= '2022-12-31']
    wave_summary = pd.read_csv('wave_summary.csv', parse_dates=['start_date', 'end_date', 'peak_case_date'])
    return national_timeline, wave_summary

national_timeline, wave_summary = load_data()

# --- Summary table ---
st.subheader("Wave Summary")
display_table = wave_summary[wave_summary['wave'].isin(['Wave 1', 'Wave 2', 'Wave 3'])].copy()
display_table['case_fatality_rate'] = display_table['case_fatality_rate'].round(2)
st.dataframe(
    display_table[['wave', 'start_date', 'end_date', 'duration_days',
                    'peak_daily_cases', 'peak_case_date', 'total_cases',
                    'total_deaths', 'case_fatality_rate']],
    use_container_width=True, hide_index=True
)

# --- Overlay chart: days since wave start ---
st.subheader("Case Trajectory Comparison (Normalized by Wave Start)")

waves_to_compare = ['Wave 1', 'Wave 2', 'Wave 3']
fig = go.Figure()

for wave_name in waves_to_compare:
    wave_data = national_timeline[national_timeline['wave'] == wave_name].copy().sort_values('date')
    wave_data['days_since_start'] = (wave_data['date'] - wave_data['date'].min()).dt.days
    fig.add_trace(go.Scatter(
        x=wave_data['days_since_start'], y=wave_data['daily_cases'],
        name=wave_name, mode='lines'
    ))

fig.update_layout(
    xaxis_title='Days since wave start',
    yaxis_title='Daily Cases',
    hovermode='x unified',
    height=500
)
st.plotly_chart(fig, use_container_width=True)

st.info("Wave 2 (Delta) shows both the highest peak and steepest rise, consistent with its documented severity. "
        "Wave 3 (Omicron) rose faster but peaked lower, with a markedly lower case fatality rate.")