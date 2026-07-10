import pandas as pd
import matplotlib.pyplot as plt

state_master = pd.read_parquet('state_master_cleaned.parquet')
national_timeline = pd.read_parquet('national_timeline_cleaned.parquet')
wave_summary = pd.read_csv('wave_summary.csv', parse_dates=['start_date', 'end_date', 'peak_case_date'])

# Same trailing-NaN fix as eda.py — needed here too since Step 4/5 of this
# file will reference national_timeline for the policy overlay
national_timeline = national_timeline[national_timeline['daily_cases'].notna()]

print(state_master.shape)
print(national_timeline.shape)

# ============================================================
# STEP 1: Vaccination rollout by state
# ============================================================

states_of_interest = ['Maharashtra', 'Kerala', 'Delhi', 'Uttar Pradesh', 'Bihar']

fig, ax = plt.subplots(figsize=(14, 6))
for state in states_of_interest:
    state_data = state_master[state_master['State'] == state].sort_values('date')
    ax.plot(state_data['date'], state_data['Total Doses Administered'], label=state)

ax.set_xlabel('Date')
ax.set_ylabel('Total Doses Administered (Cumulative)')
ax.set_title('Vaccination Rollout by State (Jan – Oct 2021)')
ax.legend()

fig.tight_layout()
plt.savefig('vaccination_rollout_by_state.png', dpi=150)
plt.close(fig)
print("Chart saved as vaccination_rollout_by_state.png")


# ============================================================
# STEP 2: Dose 1 vs Dose 2 coverage gap
# ============================================================

fig, ax = plt.subplots(figsize=(14, 6))
for state in states_of_interest:
    state_data = state_master[state_master['State'] == state].sort_values('date')
    gap = state_data['First Dose Administered'] - state_data['Second Dose Administered']
    ax.plot(state_data['date'], gap, label=state)

ax.set_xlabel('Date')
ax.set_ylabel('Dose 1 minus Dose 2 (people awaiting second shot)')
ax.set_title('Dose 1 / Dose 2 Coverage Gap by State')
ax.legend()

fig.tight_layout()
plt.savefig('dose_gap_by_state.png', dpi=150)
plt.close(fig)
print("Chart saved as dose_gap_by_state.png")

# Also worth a quick numeric check: as of the last available date,
# what % of first-dose recipients had NOT yet gotten their second dose
latest_date = state_master['date'].max()
latest_snapshot = state_master[state_master['date'] == latest_date]

latest_snapshot = latest_snapshot.copy()
latest_snapshot['pct_awaiting_dose2'] = (
    (latest_snapshot['First Dose Administered'] - latest_snapshot['Second Dose Administered'])
    / latest_snapshot['First Dose Administered'] * 100
)

print(f"\n=== Dose 2 gap as of {latest_date.date()} ===")
print(latest_snapshot[['State', 'First Dose Administered', 'Second Dose Administered', 'pct_awaiting_dose2']]
      .sort_values('pct_awaiting_dose2', ascending=False)
      .head(10)
      .to_string(index=False))

# ============================================================
# STEP 3: Vaccination coverage vs population — per-capita rate
# ============================================================

latest_date = state_master['date'].max()
latest_vaccination = state_master[state_master['date'] == latest_date].copy()

latest_vaccination['pct_population_vaccinated'] = (
    latest_vaccination['Total Doses Administered'] / latest_vaccination['Population'] * 100
)
latest_vaccination['pct_population_dose1'] = (
    latest_vaccination['First Dose Administered'] / latest_vaccination['Population'] * 100
)
latest_vaccination['pct_population_dose2'] = (
    latest_vaccination['Second Dose Administered'] / latest_vaccination['Population'] * 100
)

ranking = latest_vaccination.sort_values('pct_population_vaccinated', ascending=False)

print(f"=== Vaccination coverage as % of population, as of {latest_date.date()} ===")
print(ranking[['State', 'pct_population_dose1', 'pct_population_dose2', 'pct_population_vaccinated']]
      .head(15).to_string(index=False))

fig, ax = plt.subplots(figsize=(10, 12))
ax.barh(ranking['State'], ranking['pct_population_vaccinated'], color='seagreen')
ax.set_xlabel('% of Population Vaccinated (Total Doses / Population)')
ax.set_title(f'State-wise Vaccination Coverage as of {latest_date.date()}')
ax.invert_yaxis()

fig.tight_layout()
plt.savefig('vaccination_coverage_by_state.png', dpi=150)
plt.close(fig)
print("Chart saved as vaccination_coverage_by_state.png")

ranking.to_csv('vaccination_coverage_ranking.csv', index=False)
print("Saved as vaccination_coverage_ranking.csv")

# ============================================================
# STEP 4: Policy stringency overlay
# ============================================================

# Aggregate StringencyIndex_Average to national level (mean across states per date)
national_stringency = (
    state_master
    .groupby('date')['StringencyIndex_Average']
    .mean()
    .reset_index()
)

fig, ax1 = plt.subplots(figsize=(14, 6))

ax1.plot(national_timeline['date'], national_timeline['daily_cases'],
         color='steelblue', label='Daily Cases')
ax1.set_xlabel('Date')
ax1.set_ylabel('Daily Cases', color='steelblue')
ax1.tick_params(axis='y', labelcolor='steelblue')

ax2 = ax1.twinx()
ax2.plot(national_stringency['date'], national_stringency['StringencyIndex_Average'],
         color='purple', label='Stringency Index', alpha=0.7)
ax2.set_ylabel('Stringency Index (0-100)', color='purple')
ax2.tick_params(axis='y', labelcolor='purple')

plt.title('National Policy Stringency vs Daily Cases')
fig.tight_layout()
plt.savefig('stringency_vs_cases.png', dpi=150)
plt.close(fig)
print("Chart saved as stringency_vs_cases.png")

# Quick numeric check — stringency around key known dates
key_dates = {
    'Pre-lockdown (Mar 20, 2020)': '2020-03-20',
    'National lockdown announced (Mar 25, 2020)': '2020-03-25',
    'Wave 2 peak (May 6, 2021)': '2021-05-06',
    'Late 2021 (Oct 31, 2021)': '2021-10-31',
}

print("\n=== Stringency Index at key dates ===")
for label, date_str in key_dates.items():
    row = national_stringency[national_stringency['date'] == pd.Timestamp(date_str)]
    if not row.empty:
        print(f"{label}: {row['StringencyIndex_Average'].values[0]:.1f}")
    else:
        print(f"{label}: no data for this exact date")

# ============================================================
# STEP 5: Annotate key policy dates on the stringency chart
# ============================================================

# A small set of well-documented major policy moments in India's COVID timeline.
# Sourced from public record, not from the OxCGRT notes files (kept those
# aside for reference, not merged into the pipeline).
policy_annotations = {
    '2020-03-25': 'National lockdown begins',
    '2020-06-01': 'Unlock 1.0 begins (phased reopening)',
    '2021-04-05': 'Wave 2 restrictions reimpose (state-level)',
    '2021-06-01': 'Wave 2 restrictions ease nationally',
}

fig, ax1 = plt.subplots(figsize=(16, 7))

ax1.plot(national_timeline['date'], national_timeline['daily_cases'],
         color='steelblue', label='Daily Cases')
ax1.set_xlabel('Date')
ax1.set_ylabel('Daily Cases', color='steelblue')
ax1.tick_params(axis='y', labelcolor='steelblue')

ax2 = ax1.twinx()
ax2.plot(national_stringency['date'], national_stringency['StringencyIndex_Average'],
         color='purple', label='Stringency Index', alpha=0.7)
ax2.set_ylabel('Stringency Index (0-100)', color='purple')
ax2.tick_params(axis='y', labelcolor='purple')

# Add vertical lines + labels for each annotated policy moment
for date_str, label in policy_annotations.items():
    date = pd.Timestamp(date_str)
    ax1.axvline(x=date, color='gray', linestyle='--', alpha=0.5)
    ax1.text(date, ax1.get_ylim()[1]*0.95, label, rotation=90,
             verticalalignment='top', fontsize=8, color='dimgray')

plt.title('National Policy Stringency vs Daily Cases — Annotated')
fig.tight_layout()
plt.savefig('stringency_annotated.png', dpi=150)
plt.close(fig)
print("Chart saved as stringency_annotated.png")

# ============================================================
# STEP 6: Vaccination coverage vs Wave 3 severity — honest framing
# ============================================================
# Your state-level vaccination data ends Oct 2021, before Wave 3 (Jan 2022).
# You CANNOT correlate state-level vaccination coverage with state-level
# Wave 3 severity — that data simply doesn't exist in your pipeline.
# What you CAN do: present the two as parallel national facts, not a
# causal or correlational claim.

# Vaccination coverage as of the last available date (Oct 2021)
national_vaccination_final = (
    state_master[state_master['date'] == state_master['date'].max()]
    .agg(
        total_doses=('Total Doses Administered', 'sum'),
        total_population=('Population', 'sum'),
    )
)
national_pct_dose1 = (
    state_master[state_master['date'] == state_master['date'].max()]['First Dose Administered'].sum()
    / state_master[state_master['date'] == state_master['date'].max()]['Population'].sum() * 100
)

print(f"As of {state_master['date'].max().date()}, roughly {national_pct_dose1:.1f}% "
      f"of India's population had received at least one vaccine dose.")

# Wave 3 severity, from your Week 2 wave_summary table
wave3_row = wave_summary[wave_summary['wave'] == 'Wave 3'].iloc[0]
print(f"\nWave 3 (Omicron) peaked at {wave3_row['peak_daily_cases']:.0f} daily cases "
      f"on {wave3_row['peak_case_date'].date()}, with a case fatality rate of "
      f"{wave3_row['case_fatality_rate']:.2f}%.")

print("\nNOTE: These two facts are presented side by side, not as a tested "
      "correlation. A causal link between Oct 2021 vaccination levels and "
      "Wave 3 severity would require state-level Wave 3 data this project "
      "does not have.")


