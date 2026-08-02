# COVID-19 India Impact Analysis

A data analytics project examining India's COVID-19 trajectory across three waves (2020–2022) — combining epidemiological trends, testing/positivity, vaccination rollout, and government policy response into a single cleaned dataset, delivered as a live interactive Streamlit dashboard.

**[Live Dashboard →](https://covid19-india-impact-analysis-2ayutn8qxhkupagnmrxhgi.streamlit.app/)**

---

## Table of Contents

- [Project Flow](#project-flow)
- [Project Overview](#project-overview)
- [Data Sources](#data-sources)
- [Data Pipeline](#data-pipeline)
- [Dashboard Structure](#dashboard-structure)
- [Known Limitations](#known-limitations)
- [EDA Findings](#eda-findings)
- [Running It](#running-it)
- [Tech Stack](#tech-stack)
- [Status](#status)

---

## Project Flow

How this project was built, start to finish:

```mermaid
flowchart LR
    A[Week 1<br/>Data Collection<br/>& Cleaning] --> B[Week 2<br/>Epidemiological<br/>EDA]
    B --> C[Week 3<br/>Vaccination &<br/>Policy Analysis]
    C --> D[Week 4<br/>Streamlit Dashboard<br/>& Deployment]

    style A fill:#4C78A8,color:#fff
    style B fill:#54A24B,color:#fff
    style C fill:#E45756,color:#fff
    style D fill:#F58518,color:#fff
```

---

## Project Overview

This project stitches together five separate public data sources to analyze:
- **Epidemiological trends** — case/death waves, state-wise severity
- **Healthcare & testing** — positivity rates by state
- **Vaccination rollout** — state-wise dose administration
- **Policy response** — lockdown stringency overlaid on case trajectory

---

## Data Sources

| Source | File(s) | Coverage | Role |
|---|---|---|---|
| [covid19india.org](https://data.covid19india.org) (archived) | `case_time_series.csv`, `states.csv`, `statewise_tested_numbers_data.csv`, `cowin_vaccine_data_statewise.csv` | Jan 2020 – Oct 2021 | Primary backbone — national/state cases, deaths, testing, vaccination |
| [Our World in Data](https://github.com/owid/covid-19-data) | `owid_india.csv` | Jan 2020 – 2023 | Fills the Wave 3 gap at the national level |
| [OxCGRT](https://github.com/OxCGRT/covid-policy-tracker) | `OxCGRT_IND_latest.csv` | Jan 2020 – Dec 2022 | State-wise policy stringency index, lockdown timeline |
| [data.gov.in](https://data.gov.in) (Rajya Sabha reply) | `RS_Session_254_AU_1705.csv` | One-time snapshot | Gender-split vaccination doses by state (supplementary) |

```mermaid
flowchart TD
    subgraph Sources["7 Raw Data Sources"]
        S1[case_time_series.csv]
        S2[states.csv]
        S3[statewise_tested_numbers_data.csv]
        S4[cowin_vaccine_data_statewise.csv]
        S5[OxCGRT_IND_latest.csv]
        S6[owid_india.csv]
        S7[RS_Session_254_AU_1705.csv]
    end

    Sources --> Clean[main.py<br/>10-step cleaning pipeline]

    Clean --> O1[state_master_cleaned.parquet]
    Clean --> O2[national_timeline_cleaned.parquet]
    Clean --> O3[vaccination_gender_snapshot_cleaned.parquet]

    style Clean fill:#4C78A8,color:#fff
```

---

## Data Pipeline

`main.py` runs the full data cleaning pipeline:

```mermaid
flowchart TD
    S1[1. Load 7 raw CSVs] --> S2[2. Standardize date columns]
    S2 --> S3[3. Build state-name mapping]
    S3 --> S4[4. Remove non-state rows]
    S4 --> S5[5. Handle missing/zero values]
    S5 --> S6[6. Add population data<br/>for per-capita metrics]
    S6 --> S7[7. Merge into<br/>state-level master dataframe]
    S7 --> S8[8. Stitch national timeline<br/>covid19india + OWID]
    S8 --> S9[9. Add derived columns<br/>wave labels, CFR, positivity]
    S9 --> S10[10. Validate & save<br/>cleaned parquet files]

    style S1 fill:#4C78A8,color:#fff
    style S10 fill:#54A24B,color:#fff
```

**Key challenge solved at Step 8:** covid19india.org stopped updating 31 Oct 2021 — before Wave 3 (Omicron). The national timeline is stitched with Our World in Data's series from 1 Nov 2021 onward. Cross-checked at the stitch point: covid19india reports 34,285,399 total confirmed cases on 31 Oct 2021 vs OWID's 34,273,300 — a 0.04% difference, well within tolerance.

`eda.py` (Week 2) and `vaccination_policy_analysis.py` (Week 3) build on the cleaned data:

```mermaid
flowchart LR
    P[Cleaned Parquet Files] --> E[eda.py]
    P --> V[vaccination_policy_analysis.py]

    E --> E1[National timeline chart]
    E --> E2[Wave segmentation table]
    E --> E3[Wave overlay comparison]
    E --> E4[State severity ranking]
    E --> E5[Testing positivity trends]

    V --> V1[Vaccination rollout by state]
    V --> V2[Dose 1 / Dose 2 gap]
    V --> V3[Per-capita vaccination coverage]
    V --> V4[Policy stringency overlay]
    V --> V5[Annotated policy timeline]
```

---

## Dashboard Structure

The Streamlit dashboard (`app.py` + `pages/`) turns the analysis into 5 interactive pages:

```mermaid
flowchart TD
    Home[app.py<br/>Overview] --> Nav{Sidebar<br/>Navigation}
    Nav --> P1[1. State Comparison<br/>Choropleth map + ranking]
    Nav --> P2[2. Wave Analysis<br/>3-wave comparison table + chart]
    Nav --> P3[3. Vaccination Rollout<br/>Dose coverage, state picker]
    Nav --> P4[4. Policy Overlay<br/>Stringency vs case curve]

    style Home fill:#4C78A8,color:#fff
    style P1 fill:#54A24B,color:#fff
    style P2 fill:#54A24B,color:#fff
    style P3 fill:#54A24B,color:#fff
    style P4 fill:#54A24B,color:#fff
```

> Note on "interactive": GitHub renders the diagrams above as static images (via Mermaid). The dashboard itself is genuinely interactive — click through the [live link](https://covid19-india-impact-analysis-2ayutn8qxhkupagnmrxhgi.streamlit.app/) to explore the choropleth, state picker, and hoverable charts firsthand.

---

## Known Limitations

**covid19india.org stopped updating on 31 October 2021.**
- **State-level analysis** (severity ranking, choropleth, testing positivity, vaccination rollout) is limited to Jan 2020 – Oct 2021, since no clean state-level source exists for Wave 3.
- **Vaccination-vs-Wave-3 severity is not directly correlated** — state-level vaccination data ends before Wave 3 begins. National vaccination coverage (as of Oct 2021) and Wave 3 severity are presented as parallel facts, not a tested correlation.

**Data reporting gaps:** Some states have incomplete daily reporting, most notably Ladakh (~34% of dates missing in testing data) and several northeastern states. These gaps are forward-filled where appropriate for cumulative metrics.

**Population normalization** uses a single fixed 2022 population estimate (RGI/UIDAI projected figures) across the full window, rather than year-by-year changes — standard practice for per-capita COVID metrics.

**Vaccination coverage exceeding 100% of population** in some states/UTs (Dadra & Nagar Haveli and Daman & Diu, Lakshadweep, Sikkim, Goa, Himachal Pradesh, Ladakh) is a genuine, documented feature of India's vaccination data. Official "100% coverage" milestones were measured against the eligible 18+ population, not total population, and migrant/tourist vaccinations were recorded at the administering state rather than the recipient's home state. These states did genuinely complete near-universal first-dose vaccination of their eligible adults by September 2021, as officially confirmed by India's Ministry of Health.

---

## EDA Findings

**Epidemiological (Week 2):**
- **Wave 2 (Delta) was decisively India's worst wave** — peak of 414,280 daily cases on 2021-05-06, vs 97,860 for Wave 1 (2020-09-16) and 302,157 for Wave 3 (2022-01-23). Highest death toll (268,615) and peak daily deaths (6,139).
- **Wave 3 (Omicron) spread faster but was markedly less deadly** — CFR of 0.64%, well below Wave 2's 1.30% and Wave 1's 1.42%.
- **Raw case counts and per-capita rates diverge**: Maharashtra/Kerala lead raw counts (population-driven), but Lakshadweep, Kerala, Goa, and Delhi lead per-capita.
- **Kerala's trajectory diverged from the rest of India**, continuing high daily case counts well into the "inter-wave lull" of Aug–Sep 2021.

**Vaccination & Policy (Week 3):**
- **Policy stringency tracked events closely**: 62.3 (pre-lockdown) → 99.5 (national lockdown, Mar 25 2020) → 78.0 (Wave 2 peak) → 50.5 (late 2021, eased).
- **~53% of India's population had at least one dose by 31 Oct 2021.**
- **A significant Dose 1/Dose 2 gap persisted** in larger states (UP ~67%, Bihar ~63% still awaiting second dose), reflecting supply constraints and the extended Covishield dosing interval — not lower demand.

---

## Running It

```bash
pip install -r requirements.txt
python main.py                          # cleaning pipeline
python eda.py                           # Week 2 EDA
python vaccination_policy_analysis.py   # Week 3 analysis
streamlit run app.py                    # dashboard
```

**Repository structure:**
```
├── app.py                          # Dashboard entry point (Overview page)
├── pages/
│   ├── 1_State_Comparison.py
│   ├── 2_Wave_Analysis.py
│   ├── 3_Vaccination_Rollout.py
│   └── 4_Policy_Overlay.py
├── main.py                         # Data cleaning pipeline
├── eda.py                          # Week 2 epidemiological EDA
├── vaccination_policy_analysis.py  # Week 3 vaccination + policy analysis
├── india.json                      # State boundary GeoJSON for choropleth
├── requirements.txt
└── [raw CSVs + cleaned parquet files]
```

---

## Tech Stack

Python, pandas, matplotlib, plotly, Streamlit

---

## Status

- [x] Data collection & sourcing
- [x] Data cleaning pipeline
- [x] Exploratory data analysis (wave comparison, state rankings, testing positivity)
- [x] Vaccination + policy overlay
- [x] Streamlit dashboard (deployed)
- [ ] Write-up

---

## Author

Varun Walia