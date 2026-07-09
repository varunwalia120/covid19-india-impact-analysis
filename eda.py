import pandas as pd
import matplotlib.pyplot as plt

state_master = pd.read_parquet('state_master_cleaned.parquet')
national_timeline = pd.read_parquet('national_timeline_cleaned.parquet')
vaccination_gender_snapshot = pd.read_parquet('vaccination_gender_snapshot_cleaned.parquet')

# Quick check that everything loaded correctly before moving on
print(state_master.shape)
print(national_timeline.shape)
print(vaccination_gender_snapshot.shape)

print(state_master['date'].dtype)
print(national_timeline['date'].dtype)



# STEP 2: National timeline visualization

# Drop trailing rows where daily_cases is null — these are OWID's
# padding rows through Aug 2024 with no actual data, not real "Wave 3"
national_timeline = national_timeline[national_timeline['daily_cases'].notna()]

fig, ax1 = plt.subplots(figsize=(14, 6))

ax1.plot(national_timeline['date'], national_timeline['daily_cases'],
         color='steelblue', label='Daily Cases')
ax1.set_xlabel('Date')
ax1.set_ylabel('Daily Cases', color='steelblue')
ax1.tick_params(axis='y', labelcolor='steelblue')

ax2 = ax1.twinx()
ax2.plot(national_timeline['date'], national_timeline['daily_deaths'],
         color='firebrick', label='Daily Deaths')
ax2.set_ylabel('Daily Deaths', color='firebrick')
ax2.tick_params(axis='y', labelcolor='firebrick')

plt.title('India COVID-19: Daily Cases and Deaths (Jan 2020 – 2022)')
fig.tight_layout()
plt.savefig('national_timeline.png', dpi=150)
#plt.show()

print("Chart saved as national_timeline.png")


# STEP 3: Wave segmentation summary table

wave_summary = (
    national_timeline
    .groupby('wave')
    .agg(
        start_date=('date', 'min'),
        end_date=('date', 'max'),
        peak_daily_cases=('daily_cases', 'max'),
        peak_daily_deaths=('daily_deaths', 'max'),
        total_cases=('daily_cases', 'sum'),
        total_deaths=('daily_deaths', 'sum'),
    )
    .reset_index()
)

def peak_case_date(wave_name):
    wave_data = national_timeline[national_timeline['wave'] == wave_name]
    return wave_data.loc[wave_data['daily_cases'].idxmax(), 'date']

wave_summary['peak_case_date'] = wave_summary['wave'].apply(peak_case_date)

wave_summary['duration_days'] = (wave_summary['end_date'] - wave_summary['start_date']).dt.days

wave_summary['case_fatality_rate'] = (
    wave_summary['total_deaths'] / wave_summary['total_cases'] * 100
)

wave_summary = wave_summary[[
    'wave', 'start_date', 'end_date', 'duration_days',
    'peak_daily_cases', 'peak_case_date', 'peak_daily_deaths',
    'total_cases', 'total_deaths', 'case_fatality_rate'
]]

print(wave_summary.to_string(index=False))
wave_summary.to_csv('wave_summary.csv', index=False)


# STEP 4: Overlay waves on a normalized "days since wave start" axis

waves_to_compare = ['Wave 1', 'Wave 2', 'Wave 3']

fig, ax = plt.subplots(figsize=(12, 6))

for wave_name in waves_to_compare:
    wave_data = national_timeline[national_timeline['wave'] == wave_name].copy()
    wave_data = wave_data.sort_values('date')

    # Day 0 = first day of that wave; count forward from there
    wave_data['days_since_start'] = (wave_data['date'] - wave_data['date'].min()).dt.days

    ax.plot(wave_data['days_since_start'], wave_data['daily_cases'], label=wave_name)

ax.set_xlabel('Days since wave start')
ax.set_ylabel('Daily Cases')
ax.set_title('Wave Comparison: Case Trajectory by Days Since Wave Start')
ax.legend()

fig.tight_layout()
plt.savefig('wave_overlay_comparison.png', dpi=150)
plt.close(fig)

print("Chart saved as wave_overlay_comparison.png")

# STEP 5: State-wise severity ranking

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
state_totals['case_fatality_rate'] = state_totals['total_deceased'] / state_totals['total_confirmed'] * 100

# Ranking 1: by raw case count
ranking_by_raw_cases = state_totals.sort_values('total_confirmed', ascending=False)
print("=== Top 10 states by RAW case count ===")
print(ranking_by_raw_cases[['State', 'total_confirmed', 'total_deceased']].head(10).to_string(index=False))

# Ranking 2: by per-capita case rate — the fairer comparison
ranking_by_per_capita = state_totals.sort_values('cases_per_million', ascending=False)
print("\n=== Top 10 states by CASES PER MILLION ===")
print(ranking_by_per_capita[['State', 'cases_per_million', 'deaths_per_million']].head(10).to_string(index=False))

state_totals.to_csv('state_severity_ranking.csv', index=False)
print("\nSaved as state_severity_ranking.csv")


# STEP 6: Choropleth-ready state comparison

choropleth_data = state_totals[[
    'State', 'cases_per_million', 'deaths_per_million', 'case_fatality_rate'
]].copy()

choropleth_data = choropleth_data.sort_values('cases_per_million', ascending=False)

print(choropleth_data.to_string(index=False))
choropleth_data.to_csv('choropleth_data.csv', index=False)
print("\nSaved as choropleth_data.csv")

fig, ax = plt.subplots(figsize=(10, 12))
ax.barh(choropleth_data['State'], choropleth_data['cases_per_million'], color='steelblue')
ax.set_xlabel('Cases per Million')
ax.set_title('State-wise COVID-19 Cases per Million (Wave 1 + Wave 2, through Oct 2021)')
ax.invert_yaxis()  # highest at top

fig.tight_layout()
plt.savefig('state_ranking_bar.png', dpi=150)
plt.close(fig)

print("Chart saved as state_ranking_bar.png")

# ============================================================
# STEP 7: Testing positivity trends
# ============================================================

# --- National positivity trend ---
# Aggregate state_master by date to get a national daily view
national_positivity = (
    state_master
    .groupby('date')
    .agg(
        total_positive=('Positive', 'sum'),
        total_tested=('Total Tested', 'sum'),
    )
    .reset_index()
)
national_positivity['positivity_rate'] = (
    national_positivity['total_positive'] / national_positivity['total_tested'] * 100
)

fig, ax1 = plt.subplots(figsize=(14, 6))
ax1.plot(national_positivity['date'], national_positivity['positivity_rate'],
         color='darkorange', label='Positivity Rate (%)')
ax1.set_xlabel('Date')
ax1.set_ylabel('Positivity Rate (%)', color='darkorange')
ax1.tick_params(axis='y', labelcolor='darkorange')

# Overlay daily cases on secondary axis to visually check alignment
ax2 = ax1.twinx()
national_cases_subset = national_timeline[national_timeline['date'] <= national_positivity['date'].max()]
ax2.plot(national_cases_subset['date'], national_cases_subset['daily_cases'],
         color='steelblue', alpha=0.5, label='Daily Cases')
ax2.set_ylabel('Daily Cases', color='steelblue')
ax2.tick_params(axis='y', labelcolor='steelblue')

plt.title('National Testing Positivity Rate vs Daily Cases')
fig.tight_layout()
plt.savefig('positivity_vs_cases.png', dpi=150)
plt.close(fig)
print("Chart saved as positivity_vs_cases.png")

# --- State-wise positivity comparison (a few high-profile states) ---
states_of_interest = ['Maharashtra', 'Kerala', 'Delhi', 'Uttar Pradesh']

fig, ax = plt.subplots(figsize=(14, 6))
for state in states_of_interest:
    state_data = state_master[state_master['State'] == state].sort_values('date')
    ax.plot(state_data['date'], state_data['test_positivity_rate'], label=state)

ax.set_xlabel('Date')
ax.set_ylabel('Test Positivity Rate (%)')
ax.set_title('Test Positivity Rate — Selected States')
ax.legend()

fig.tight_layout()
plt.savefig('state_positivity_comparison.png', dpi=150)
plt.close(fig)
print("Chart saved as state_positivity_comparison.png")