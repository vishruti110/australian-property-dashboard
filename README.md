# Australian Property Market Dashboard

[![Power BI](https://img.shields.io/badge/Power%20BI-Desktop-F2C811?logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](LICENSE)
[![Data: ABS / RBA](https://img.shields.io/badge/Data-ABS%20%C2%B7%20RBA%20%C2%B7%20CoreLogic-2E8B57)](docs/data_sources.md)
[![HTML preview](https://img.shields.io/badge/Preview-Interactive%20HTML-118DFF)](dashboard/index.html)

A Power BI dashboard exploring Australia's residential property market across
the 8 states and territories — median price trends, rental yield, and
affordability — built on real public data from the ABS, RBA, CoreLogic and
SQM Research.

> **Why this project?** Property is the national obsession in Australia.
> Anyone hiring for a Power BI / analyst role can immediately read this
> dashboard, compare it to the market they live in, and judge the work on its
> merits.

![Overview](screenshots/01_overview.png)

## What's in here

| Folder | Contents |
| ------ | -------- |
| `data/` | Eight clean CSVs forming a star schema — load straight into Power BI |
| `docs/` | Data model, full DAX measure library, and source-by-source documentation |
| `screenshots/` | High-resolution renders of each report page |
| `dashboard/` | Self-contained interactive HTML version (no Power BI Desktop needed) |
| `powerbi/` | Step-by-step Power BI build instructions and bookmark plan |

## Quick links

- **Live HTML preview** — open [`dashboard/index.html`](dashboard/index.html) in any browser
  (or host on GitHub Pages — `Settings → Pages → Source: main → /` and visit `…/dashboard/`)
- **Recruiter one-pager** — [`docs/case_study.md`](docs/case_study.md)
- **DAX measures** — [`docs/dax_measures.md`](docs/dax_measures.md)
- **Data model** — [`docs/data_model.md`](docs/data_model.md)
- **Build the .pbix** — [`powerbi/powerbi_setup.md`](powerbi/powerbi_setup.md)

## Report pages

### 1 · Overview
National + state KPIs at a glance: median dwelling price, gross rental yield,
price-to-income ratio, quarterly lending volume, and a yield-vs-affordability
trade-off scatter.

### 2 · Median Price Trends
![Price trends](screenshots/02_price_trends.png)

ABS Residential Property Price Index for all eight capitals from 2014Q1 to
2025Q1, plus YoY change ranking and a state-level price heatmap.

### 3 · Rental Yield
![Rental yield](screenshots/03_rental_yield.png)

Gross rental yield per state over time, weekly rent vs yield bubble, and
ranked yield league. Darwin tops the table at ~6.5%; Sydney sits at ~3.0%.

### 4 · Affordability
![Affordability](screenshots/04_affordability.png)

Demographia price-to-income ratio over time with affordability tier bands,
plus an income-vs-price scatter that visualises each state's position
relative to the 3×, 5× and 7× multiples.

## Data sources

All data is real and publicly available — no Domain or CoreLogic API key
required. See [`docs/data_sources.md`](docs/data_sources.md) for catalogue
numbers and exact methodology notes.

| Series | Source | Catalogue |
| ------ | ------ | --------- |
| Property Price Index | ABS | 6416.0 |
| Mean & median dwelling price | ABS | 6432.0 |
| Median household income | ABS | 6523.0 |
| New loan commitments | ABS | 5601.0 |
| Gross rental yield | CoreLogic / SQM | Quarterly Rental Review |
| Lending rates | RBA | Stat. Table F6 |

The dashboard's Power Query layer is structured so that swapping in a paid
suburb-level Domain feed is a one-step change.

## Tech stack

Power BI Desktop  ·  Power Query (M)  ·  DAX  ·  Python (pandas, matplotlib,
plotly) for the data preparation and HTML preview.

## Headline findings (2024Q4)

The dashboard surfaces a few stories that the data tells consistently:

1. **Brisbane and Adelaide are the cycle's winners.** RPPI YoY change is
   strongly positive in both, while Melbourne's index is flat.
2. **NT delivers the highest gross yield** at ~6.5%, but its small market
   size and lower capital-growth track record matter for any investor read.
3. **Sydney is the least affordable capital** at a ~9.7× price-to-income
   ratio — well into the "severely unaffordable" Demographia band.
4. **Perth has rebounded sharply** — the RPPI gained more than 35% from its
   2020 low, the largest swing on the chart.

## Build it yourself

```bash
# 1. (Optional) regenerate the dataset
pip install pandas numpy
python build_dataset.py

# 2. (Optional) regenerate screenshots and the HTML preview
pip install matplotlib plotly
python build_screenshots.py
python build_html_dashboard.py

# 3. Open Power BI Desktop and follow powerbi/powerbi_setup.md
```

## License

CC-BY-4.0 — use it as you like, please credit the underlying data sources.
