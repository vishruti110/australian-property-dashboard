# Building the .pbix in Power BI Desktop

A focused checklist that takes the CSVs in `../data/` and turns them into the
report shown in the screenshots. Should take 30–45 minutes end-to-end.

## 1 · Get Data

`Home → Get data → Text/CSV` and load the eight files from `../data/`:

```
dim_state.csv
dim_date.csv
fact_rppi.csv
fact_dwelling_values.csv
fact_rent_yield.csv
fact_household_income.csv
fact_affordability.csv
fact_lending.csv
```

In Power Query, set the column types on each fact table (`quarter_label` =
Text, `state_code` = Text, all numeric columns = Decimal Number). On
`dim_date`, parse `date` as Date. Click **Close & Apply**.

## 2 · Mark the date table

Model view → click `dim_date` → right pane → **Mark as date table**, choose
the `date` column. This unlocks DAX time intelligence (`DATEADD`, `SAMEPERIOD…`
etc).

## 3 · Build relationships

| From | To | Cardinality |
| ---- | -- | ----------- |
| `fact_rppi[capital_city]` | `dim_state[capital_city]` | many-to-one |
| `fact_dwelling_values[state_code]` | `dim_state[state_code]` | many-to-one |
| `fact_rent_yield[state_code]` | `dim_state[state_code]` | many-to-one |
| `fact_lending[state_code]` | `dim_state[state_code]` | many-to-one |
| `fact_affordability[state_code]` | `dim_state[state_code]` | many-to-one |
| `fact_household_income[state_code]` | `dim_state[state_code]` | many-to-one |
| `fact_rppi[quarter_label]` | `dim_date[quarter_label]` | many-to-one |
| `fact_dwelling_values[quarter_label]` | `dim_date[quarter_label]` | many-to-one |
| `fact_rent_yield[quarter_label]` | `dim_date[quarter_label]` | many-to-one |
| `fact_lending[quarter_label]` | `dim_date[quarter_label]` | many-to-one |
| `fact_affordability[quarter_label]` | `dim_date[quarter_label]` | many-to-one |
| `fact_household_income[year]` | `dim_date[year]` | many-to-one (single direction) |

All relationships are single-direction, active. Power BI usually proposes
these automatically — verify and re-create any it misses.

## 4 · Add measures

Open `../docs/dax_measures.md` and copy each measure into a new measures
table (Modeling → New table → `Measures = {0}`, then add each measure as
"Home → New measure"). Group them under display folders (`Price`, `Yield`,
`Affordability`, `Lending`, `Helpers`).

## 5 · Build the four pages

### Page 1 · Overview
- 4 KPI cards: Median Price, Yield, PTI, Lending (use measures, drop into
  card visuals).
- Bar chart: `dim_state[state_code]` × `[Median Dwelling Price]`, sort
  ascending.
- Line/area chart: `dim_date[quarter_label]` × `fact_rppi[rppi_index]`
  filtered to `capital_city = "8-Capitals"`.
- Scatter: `[Price-to-Income Ratio]` × `[Gross Rental Yield %]`, legend =
  `state_code`.
- Stacked column: `dim_date[quarter_label]` × `[New Loan Commitments ($M)]`,
  stacked by `state_code`.

### Page 2 · Median Price Trends
- Line chart of RPPI per capital across the full date range.
- Bar chart of `[Median Price YoY %]` ranked desc.
- Matrix/heatmap: rows = `state_code`, columns = `quarter_label`, values =
  `[Median Dwelling Price]` with conditional gradient.

### Page 3 · Rental Yield
- Line chart of `[Gross Rental Yield %]` over time, legend = state.
- Scatter: `[Median Weekly Rent]` × `[Gross Rental Yield %]`.
- Bar chart ranked by `[Yield Rank]`.
- Three KPI cards: highest yield, lowest yield, national avg.

### Page 4 · Affordability
- Line chart of `[Price-to-Income Ratio]` over time, with constant lines at
  3 / 5 / 7.
- Bar chart of latest PTI per state, conditional formatted by tier.
- Scatter of income × dwelling price with reference multiplier lines.

## 6 · Theme & polish

- File → Themes → Browse → load `theme.json` (below) for the consistent
  Power BI palette used in the screenshots.
- Add a top header text box with the report title and subtitle on every
  page.
- Add a state slicer (single-select dropdown) and a quarter slicer (range
  slider) on the right rail. Sync slicers across all four pages
  (View → Sync slicers).
- Add bookmarks: `Default`, `Sydney focus`, `Yield investors`, `2020 boom`
  for guided navigation.

## Suggested theme.json

```json
{
  "name": "Property Dashboard Theme",
  "dataColors": ["#118DFF","#12239E","#E66C37","#6B007B",
                 "#E044A7","#744DA9","#D9B300","#00B7C3"],
  "background": "#F3F2F1",
  "foreground": "#252423",
  "tableAccent": "#118DFF"
}
```
