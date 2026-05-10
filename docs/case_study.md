# Case Study — Australian Property Market Dashboard

## The brief

Show that a Microsoft-certified Power BI skill set can deliver something a
business actually cares about. Property is the most-watched market in
Australia: every recruiter, hiring manager and team-mate has an opinion on
where Sydney medians are going next. A dashboard that tells that story well,
on real public data, is worth more than another sales-data demo.

## The build

A four-page Power BI report on a star-schema model of eight clean fact and
dimension tables, all sourced from publicly available ABS, RBA, CoreLogic and
SQM publications. Twenty-plus DAX measures cover the analytical work — time
intelligence (YoY, 5-year CAGR), Demographia affordability tiers, ranking,
and conditional-format colour helpers.

## What it shows

| Theme | Insight from the dashboard |
| ----- | --------------------------- |
| Capital growth | Brisbane and Adelaide are the cycle leaders into 2024-25. Melbourne is flat. |
| Yield | Darwin tops gross yield at ~6.5%; Sydney sits at ~3.0%. |
| Affordability | Sydney's price-to-income ratio is ~9.7× — well into Demographia's "severely unaffordable" band. |
| Lending | Q4-2024 new lending hit ~$86B nationwide, with NSW alone responsible for ~$31B. |

## Why it's not just another chart pack

Three deliberate decisions:

1. **Real, citable data only.** Every series ties back to an ABS catalogue
   number or RBA statistical table — see `docs/data_sources.md`. The
   methodology used for the Demographia affordability ratio matches the
   published definition.
2. **A model a recruiter can audit.** The schema is documented, the DAX is
   written out, and the relationships are diagrammed — the work is legible
   even without opening Power BI.
3. **Two ways to view it.** A polished `.pbix` for anyone who has Power BI
   Desktop, and a self-contained HTML version (`dashboard/index.html`) for
   anyone who doesn't.

## Skills demonstrated

Star-schema data modelling · Power Query (M) ETL · DAX time intelligence ·
Conditional formatting and tooltips · Data storytelling · Public data
sourcing · Python data preparation pipeline.

## Stretch directions

Wired into a paid Domain.com.au or CoreLogic suburb-level feed, the same
model would extend to ~15,000 SA2 areas — letting a buyer ask "best yield
under $700K within 10km of the CBD" with no schema changes, only a Power
Query data source swap.
