import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="Policy Overlay", layout="wide")
st.title("Policy Stringency vs Case Trajectory")

@st.cache_data
def load_data():
    state_master = pd.read_parquet('state_master_cleaned.parquet')
    national_timeline = pd.read_parquet('national_timeline_cleaned.parquet')
    national_timeline = national_timeline[national_timeline['daily_cases'].notna()]
    national_timeline = national_timeline[national_timeline['date'] <= '2022-12-31']

    national_stringency = (
        state_master.groupby('date')['StringencyIndex_Average'].mean().reset_index()
    )
    return national_timeline, national_stringency

national_timeline, national_stringency = load_data()

policy_annotations = {
    '2020-03-25': 'National lockdown begins',
    '2020-06-01': 'Unlock 1.0 begins',
    '2021-04-05': 'Wave 2 restrictions reimpose',
    '2021-06-01': 'Wave 2 restrictions ease',
}

fig = go.Figure()
fig.add_trace(go.Scatter(x=national_timeline['date'], y=national_timeline['daily_cases'],
                          name='Daily Cases', line=dict(color='steelblue')))
fig.add_trace(go.Scatter(x=national_stringency['date'], y=national_stringency['StringencyIndex_Average'],
                          name='Stringency Index', yaxis='y2', line=dict(color='purple')))

for date_str, label in policy_annotations.items():
    fig.add_vline(x=pd.Timestamp(date_str).timestamp() * 1000, line_dash="dash",
                  line_color="gray", opacity=0.5,
                  annotation_text=label, annotation_position="top", annotation=dict(textangle=-90, font_size=10))

fig.update_layout(
    yaxis=dict(title='Daily Cases'),
    yaxis2=dict(title='Stringency Index (0-100)', overlaying='y', side='right'),
    hovermode='x unified',
    height=550
)
st.plotly_chart(fig, use_container_width=True)

st.subheader("Stringency Index at Key Moments")
key_dates = {
    'Pre-lockdown (Mar 20, 2020)': '2020-03-20',
    'National lockdown announced (Mar 25, 2020)': '2020-03-25',
    'Wave 2 peak (May 6, 2021)': '2021-05-06',
    'Late 2021 (Oct 31, 2021)': '2021-10-31',
}
rows = []
for label, date_str in key_dates.items():
    row = national_stringency[national_stringency['date'] == pd.Timestamp(date_str)]
    value = row['StringencyIndex_Average'].values[0] if not row.empty else None
    rows.append({'Moment': label, 'Stringency Index': value})
st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

st.caption(
    "Wave 2 restriction dates are approximate national reference points — unlike the 2020 nationwide "
    "lockdown, Wave 2 restrictions were imposed and eased state-by-state at different times."
)