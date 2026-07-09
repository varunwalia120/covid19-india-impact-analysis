import pandas as pd

# STEP 1: Load raw data

national_cases = pd.read_csv('case_time_series.csv')
vaccination_state = pd.read_csv('cowin_vaccine_data_statewise.csv')
vaccination_gender_snapshot = pd.read_csv('RS_Session_254_AU_1705.csv')
national_cases_owid = pd.read_csv('owid_india.csv')
policy_stringency = pd.read_csv('OxCGRT_IND_latest.csv')
state_cases = pd.read_csv('states.csv')
state_testing = pd.read_csv('statewise_tested_numbers_data.csv')

# STEP 2: Standardize dates

national_cases['date'] = pd.to_datetime(national_cases['Date_YMD'])
vaccination_state['date'] = pd.to_datetime(vaccination_state['Updated On'], format='%d/%m/%Y')
national_cases_owid['date'] = pd.to_datetime(national_cases_owid['date'])
policy_stringency['date'] = pd.to_datetime(policy_stringency['Date'], format='%Y%m%d')
state_cases['date'] = pd.to_datetime(state_cases['Date'])
state_testing['date'] = pd.to_datetime(state_testing['Updated On'], format='%d/%m/%Y')

date_standardized_files = {
    'national_cases':       national_cases,
    'vaccination_state':    vaccination_state,
    'national_cases_owid':  national_cases_owid,
    'policy_stringency':    policy_stringency,
    'state_cases':          state_cases,
    'state_testing':        state_testing,
}

for name, df in date_standardized_files.items():
    print(f"{name:22s} → dtype: {df['date'].dtype} | range: {df['date'].min()} to {df['date'].max()}")

# STEP 3: Build the state-name mapping dictionary

state_name_mapping = {
    'Dadra and Nagar Haveli': 'Dadra and Nagar Haveli and Daman and Diu',
    'Daman and Diu':          'Dadra and Nagar Haveli and Daman and Diu',
}

vaccination_gender_snapshot['State/UT'] = (
    vaccination_gender_snapshot['State/UT'].replace(state_name_mapping)
)

vaccination_gender_snapshot = (
    vaccination_gender_snapshot
    .groupby('State/UT', as_index=False)[
        ['Doses Administered - Male', 'Doses Administered - Female']
    ].sum()
)

state_cases = state_cases[~state_cases['State'].isin(['India', 'State Unassigned'])]
vaccination_state = vaccination_state[vaccination_state['State'] != 'India']
vaccination_gender_snapshot = vaccination_gender_snapshot[
    vaccination_gender_snapshot['State/UT'] != 'Total'
]

files_with_state_columns = {
    'state_cases':                  (state_cases, 'State'),
    'vaccination_state':             (vaccination_state, 'State'),
    'state_testing':                 (state_testing, 'State'),
    'policy_stringency':              (policy_stringency, 'RegionName'),
    'vaccination_gender_snapshot':    (vaccination_gender_snapshot, 'State/UT'),
}

for name, (df, col) in files_with_state_columns.items():
    n_states = df[col].nunique()
    print(f"{name:28s} → {n_states} unique states/UTs")

# STEP 4: Handle missing/zero values

def check_missing_dates(df, date_col, group_col, name):
    print(f"\n--- {name} ---")
    for state, group in df.groupby(group_col):
        full_range = pd.date_range(group[date_col].min(), group[date_col].max())
        missing = full_range.difference(group[date_col])
        if len(missing) > 0:
            print(f"{state}: {len(missing)} missing dates out of {len(full_range)}")

check_missing_dates(state_cases, 'date', 'State', 'state_cases')
check_missing_dates(state_testing, 'date', 'State', 'state_testing')
check_missing_dates(vaccination_state, 'date', 'State', 'vaccination_state')

cumulative_cols_cases = ['Confirmed', 'Recovered', 'Deceased']
state_cases[cumulative_cols_cases] = (
    state_cases.sort_values('date').groupby('State')[cumulative_cols_cases].ffill()
)

vaccination_state['Total Doses Administered'] = (
    vaccination_state.sort_values('date').groupby('State')['Total Doses Administered'].ffill()
)

# STEP 5: Add population data for normalization
# (Old file-based read_csv block removed — replaced entirely by the
# hardcoded, sourced population table below. Only ONE population
# block should exist; having both was the source of confusion.)

state_population = pd.DataFrame({
    'State': [
        'Andaman and Nicobar Islands', 'Andhra Pradesh', 'Arunachal Pradesh', 'Assam',
        'Bihar', 'Chandigarh', 'Chhattisgarh',
        'Dadra and Nagar Haveli and Daman and Diu', 'Delhi', 'Goa', 'Gujarat',
        'Haryana', 'Himachal Pradesh', 'Jammu and Kashmir', 'Jharkhand', 'Karnataka',
        'Kerala', 'Ladakh', 'Lakshadweep', 'Madhya Pradesh', 'Maharashtra', 'Manipur',
        'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha', 'Puducherry', 'Punjab',
        'Rajasthan', 'Sikkim', 'Tamil Nadu', 'Telangana', 'Tripura', 'Uttar Pradesh',
        'Uttarakhand', 'West Bengal'
    ],
    'Population': [
        402000, 52972000, 1548000, 35378000,
        124919000, 1219000, 29836000,
        644174, 20965000, 1567000, 70648000,
        29846000, 7431000, 13505000, 38969000, 67268000,
        35633000, 299000, 68000, 85548000, 125411000, 3194000,
        3318000, 1227000, 2213000, 44162000, 1362786, 30535000,
        80153000, 683000, 76631000, 37907000, 4109000, 233297000,
        11518000, 98604000
    ]
})

states_in_data = set(state_cases['State'].unique())
states_in_population = set(state_population['State'].unique())
missing_population = states_in_data - states_in_population
if missing_population:
    print("WARNING: no population data for:", missing_population)
else:
    print("All states matched — population data ready to merge.")

state_cases = state_cases.merge(state_population, on='State', how='left')
state_cases['cases_per_million'] = state_cases['Confirmed'] / state_cases['Population'] * 1_000_000
state_cases['deaths_per_million'] = state_cases['Deceased'] / state_cases['Population'] * 1_000_000

# STEP 6: Merge into a single state-level master dataframe
# (THIS WAS THE MISSING STEP — state_master is created here)

state_master = state_cases.merge(
    state_testing, on=['State', 'date'], how='left', suffixes=('', '_testing')
)

state_master = state_master.merge(
    vaccination_state, on=['State', 'date'], how='left', suffixes=('', '_vaccine')
)

policy_stringency_renamed = policy_stringency.rename(columns={'RegionName': 'State'})
state_master = state_master.merge(
    policy_stringency_renamed[['State', 'date', 'StringencyIndex_Average',
                                 'C6M_Stay at home requirements',
                                 'ConfirmedCases', 'ConfirmedDeaths']],
    on=['State', 'date'], how='left', suffixes=('', '_oxcgrt')
)

print("state_master shape:", state_master.shape)
print("state_master date range:", state_master['date'].min(), '-', state_master['date'].max())

# STEP 7: Stitch the national timeline (covid19india + OWID)

stitch_date = pd.Timestamp('2021-10-31')

national_pre_stitch = national_cases[national_cases['date'] <= stitch_date][
    ['date', 'Daily Confirmed', 'Daily Deceased', 'Total Confirmed', 'Total Deceased']
].rename(columns={
    'Daily Confirmed': 'daily_cases',
    'Daily Deceased': 'daily_deaths',
    'Total Confirmed': 'total_cases',
    'Total Deceased': 'total_deaths',
})

national_post_stitch = national_cases_owid[national_cases_owid['date'] > stitch_date][
    ['date', 'new_cases_smoothed', 'new_deaths_smoothed', 'total_cases', 'total_deaths']
].rename(columns={
    'new_cases_smoothed': 'daily_cases',
    'new_deaths_smoothed': 'daily_deaths',
})

national_timeline = pd.concat([national_pre_stitch, national_post_stitch], ignore_index=True)
national_timeline = national_timeline.sort_values('date').reset_index(drop=True)

print("national_timeline stitched range:", national_timeline['date'].min(), '-', national_timeline['date'].max())
print(national_timeline[(national_timeline['date'] >= '2021-10-28') & (national_timeline['date'] <= '2021-11-03')])

# STEP 8: Add derived columns

def assign_wave(date):
    if date <= pd.Timestamp('2021-02-14'):
        return 'Wave 1'
    elif date <= pd.Timestamp('2021-07-31'):
        return 'Wave 2'
    elif date >= pd.Timestamp('2021-12-01'):
        return 'Wave 3'
    else:
        return 'Inter-wave lull'

state_master['wave'] = state_master['date'].apply(assign_wave)
national_timeline['wave'] = national_timeline['date'].apply(assign_wave)

state_master['case_fatality_rate'] = state_master['Deceased'] / state_master['Confirmed'] * 100
state_master['case_fatality_rate'] = state_master['Deceased'] / state_master['Confirmed'] * 100

state_master['Positive'] = (
    state_master['Positive'].astype(str).str.replace(',', '').str.strip()
)
state_master['Positive'] = pd.to_numeric(state_master['Positive'], errors='coerce')

state_master['Total Tested'] = (
    state_master['Total Tested'].astype(str).str.replace(',', '').str.strip()
)
state_master['Total Tested'] = pd.to_numeric(state_master['Total Tested'], errors='coerce')

state_master['test_positivity_rate'] = state_master['Positive'] / state_master['Total Tested'] * 100

# STEP 9: Fix object columns before saving

for col in state_master.columns:

    if state_master[col].dtype == "object" or str(state_master[col].dtype) == "string":

        # Skip text columns
        if col in ["State", "wave"]:
            continue

        cleaned = (
            state_master[col]
            .astype(str)
            .str.replace(",", "", regex=False)
            .str.strip()
            .replace({"nan": pd.NA, "": pd.NA})
        )

        converted = pd.to_numeric(cleaned, errors="coerce")

        if converted.notna().sum() > 0:
            state_master[col] = converted
        else:
            state_master[col] = cleaned

# Save cleaned files
state_master.to_parquet(
    "state_master_cleaned.parquet",
    index=False,
    engine="pyarrow"
)

national_timeline.to_parquet(
    "national_timeline_cleaned.parquet",
    index=False,
    engine="pyarrow"
)

vaccination_gender_snapshot.to_parquet(
    "vaccination_gender_snapshot_cleaned.parquet",
    index=False,
    engine="pyarrow"
)

print("\nCleaning pipeline complete. Saved 3 cleaned files.")