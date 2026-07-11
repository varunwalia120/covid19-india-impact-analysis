# COVID-19 India Impact Analysis

A data analytics project examining India's COVID-19 trajectory across three waves (2020–2022) — combining epidemiological trends, testing/positivity, vaccination rollout, and government policy response into a single cleaned dataset, built toward an interactive Streamlit dashboard.

## Project Overview

This project stitches together five separate public data sources to analyze:
- **Epidemiological trends** — case/death waves, state-wise severity
- **Healthcare & testing** — positivity rates by state
- **Vaccination rollout** — state-wise dose administration
- **Policy response** — lockdown stringency overlaid on case trajectory

## Data Sources

| Source | File(s) | Coverage | Role |
|---|---|---|---|
| [covid19india.org](https://data.covid19india.org) (archived) | `case_time_series.csv`, `states.csv`, `statewise_tested_numbers_data.csv`, `cowin_vaccine_data_statewise.csv` | Jan 2020 – Oct 2021 | Primary backbone — national/state cases, deaths, testing, vaccination |
| [Our World in Data](https://github.com/owid/covid-19-data) | `owid_india.csv` | Jan 2020 – 2023 | Fills the Wave 3 gap at the national level (see Known Limitations) |
| [OxCGRT](https://github.com/OxCGRT/covid-policy-tracker) | `OxCGRT_IND_latest.csv` | Jan 2020 – Dec 2022 | State-wise policy stringency index, lockdown timeline |
| [data.gov.in](https://data.gov.in) (Rajya Sabha reply) | `RS_Session_254_AU_1705.csv` | One-time snapshot | Gender-split vaccination doses by state (supplementary) |

## Known Limitations

**covid19india.org stopped updating on 31 October 2021.** This means the primary data source has no coverage of Wave 3 (Omicron, Jan–Feb 2022) at the state level. To address this:
- **National-level trend** is extended through Wave 3 by stitching in Our World in Data's `new_cases_smoothed`/`new_deaths_smoothed` columns from 1 November 2021 onward. The two sources were cross-checked at the stitch point (31 Oct 2021: covid19india reports 34,285,399 total confirmed cases vs OWID's 34,273,300 — a 0.04% difference, well within acceptable tolerance).
- **State-level analysis** (severity ranking, choropleth, testing positivity, vaccination rollout) is limited to Jan 2020 – Oct 2021, since no clean state-level data source exists for Wave 3.
- **Vaccination-vs-Wave-3 severity is not directly correlated** in this project, since state-level vaccination data ends before Wave 3 begins. National vaccination coverage (as of Oct 2021) and Wave 3 severity are presented as parallel facts, not a tested correlation.

**Data reporting gaps:** Some states have incomplete daily reporting in the testing dataset, most notably Ladakh (~34% of dates missing) and several northeastern states (Manipur, Meghalaya, Tripura, Sikkim). These gaps are forward-filled where appropriate for cumulative metrics; state-specific findings should be read with this in mind.

**Population normalization** uses a single fixed 2022 population estimate (RGI/UIDAI projected figures) applied across the full Jan 2020–2022 window, rather than year-by-year population changes. This is standard practice for per-capita COVID metrics; the effect of not adjusting year-to-year is small.

**Vaccination coverage exceeding 100% of population in some states/UTs** (Dadra & Nagar Haveli and Daman & Diu, Lakshadweep, Sikkim, Goa, Himachal Pradesh, Ladakh) is a genuine, documented feature of India's vaccination data, not a pipeline error. It reflects two factors: (1) official "100% coverage" milestones were measured against the eligible 18+ population, not total population including children, which this project uses as its denominator; and (2) migrant worker and tourist vaccinations were recorded at the administering state rather than the recipient's home state, disproportionately inflating small states/UTs and tourist destinations. These states did genuinely complete near-universal first-dose vaccination of their eligible adult population by September 2021, as officially confirmed by India's Ministry of Health.

## EDA Findings (Week 2 — Epidemiological)

- **Wave 2 (Delta) was decisively India's worst wave** — peak of 414,280 daily cases on 2021-05-06, versus 97,860 for Wave 1 (2020-09-16) and 302,157 for Wave 3 (2022-01-23). Wave 2 also carried the highest death toll (268,615) and the daily peak death count (6,139).
- **Wave 3 (Omicron) spread faster but was markedly less deadly** — case fatality rate of 0.64%, well below Wave 2's 1.30% and Wave 1's 1.42%, consistent with the broadly documented Omicron pattern of higher transmissibility and lower severity.
- **Raw case counts and per-capita rates tell different stories.** Maharashtra and Kerala top the raw case count ranking (6.6M and 5.0M respectively) partly due to population size, but the per-capita ranking is led by Lakshadweep (~15% of its population infected) and Kerala — with Delhi and Goa also ranking far higher per-capita than their raw-count position would suggest.
- **Kerala's case trajectory diverged from the rest of India** — it continued reporting tens of thousands of daily cases well into the "inter-wave lull" period (August–September 2021), after most other states' Wave 2 had subsided.

## EDA Findings (Week 3 — Vaccination & Policy)

- **Policy stringency tracked major events closely.** The stringency index jumped from 62.3 (Mar 20, 2020) to 99.5 (Mar 25, 2020) with the national lockdown, held at a still-high 78.0 during the Wave 2 peak (May 2021), and eased to 50.5 by late Oct 2021 as restrictions relaxed nationally.
- **By 31 October 2021, roughly 53% of India's population had received at least one vaccine dose.** Several smaller states/UTs — Dadra & Nagar Haveli and Daman & Diu, Lakshadweep, Sikkim, Goa, Himachal Pradesh — led per-capita coverage, consistent with official government announcements of near-universal adult vaccination in these regions by September 2021.
- **A significant Dose 1 / Dose 2 gap persisted through Oct 2021**, especially in larger, more populous states (Uttar Pradesh at ~67% of first-dose recipients still awaiting their second dose, Bihar at ~63%) — reflecting vaccine supply constraints and the extended dosing interval policy for Covishield during this period, rather than lower demand.
- **Vaccination and Wave 3 are presented side by side, not as a proven causal link** — this project's data does not support a direct state-level correlation between Oct 2021 vaccination coverage and Wave 3 (Omicron) outcomes, given the state-level data gap described above.

## Pipeline

`main.py` runs the full data cleaning pipeline:

1. Load all 7 raw CSVs
2. Standardize date columns (each source uses a different format)
3. Build state-name mapping (reconcile naming across sources, e.g. merged UTs)
4. Remove non-state aggregate rows (national totals, "unassigned" rows)
5. Handle missing/zero values (forward-fill for cumulative columns)
6. Add population data for per-capita normalization
7. Merge into a single state-level master dataframe
8. Stitch the national timeline (covid19india + OWID)
9. Add derived columns (wave labels, case fatality rate, test positivity rate)
10. Validate output (cross-check state-summed totals against national totals) and save cleaned files

`eda.py` runs the Week 2 epidemiological analysis:

1. Load cleaned parquet files
2. National timeline visualization
3. Wave segmentation summary table
4. Wave overlay comparison (normalized "days since wave start")
5. State-wise severity ranking (raw count and per-capita)
6. Choropleth-ready state comparison data
7. Testing positivity trends (national and state-wise)

`vaccination_policy_analysis.py` runs the Week 3 vaccination and policy analysis:

1. Vaccination rollout by state (cumulative doses over time)
2. Dose 1 vs Dose 2 coverage gap by state
3. Vaccination coverage as % of population (per-capita)
4. Policy stringency overlay against national case curve
5. Annotated policy timeline (national lockdown, reopening phases)
6. Vaccination vs Wave 3 severity — parallel facts, not a correlation claim

### Running it

```bash
pip install pandas pyarrow matplotlib
python main.py
python eda.py
python vaccination_policy_analysis.py
```

**`main.py` outputs:**
- `state_master_cleaned.parquet` — state-wise daily cases, deaths, testing, vaccination, and policy stringency
- `national_timeline_cleaned.parquet` — stitched national daily case/death series, Jan 2020 – 2023
- `vaccination_gender_snapshot_cleaned.parquet` — one-time gender-split vaccination snapshot

**`eda.py` outputs:**
- `national_timeline.png`, `wave_overlay_comparison.png`, `state_ranking_bar.png`, `positivity_vs_cases.png`, `state_positivity_comparison.png` — charts
- `wave_summary.csv`, `state_severity_ranking.csv`, `choropleth_data.csv` — supporting tables (regenerable, not committed)

**`vaccination_policy_analysis.py` outputs:**
- `vaccination_rollout_by_state.png`, `dose_gap_by_state.png`, `vaccination_coverage_by_state.png`, `stringency_vs_cases.png`, `stringency_annotated.png` — charts
- `vaccination_coverage_ranking.csv` — supporting table (regenerable, not committed)

## Live Dashboard

**[covid19-india-impact-analysis.streamlit.app](https://covid19-india-impact-analysis-2ayutn8qxhkupagnmrxhgi.streamlit.app/)**

5 pages: Overview, State Comparison, Wave Analysis, Vaccination Rollout, Policy Overlay.

## Tech Stack

Python, pandas, matplotlib, plotly, Streamlit

## Status

- [x] Data collection & sourcing
- [x] Data cleaning pipeline
- [x] Exploratory data analysis (wave comparison, state rankings, testing positivity)
- [x] Vaccination + policy overlay
- [x] Streamlit dashboard (deployed)
- [ ] Write-up

## Author

Varun Walia