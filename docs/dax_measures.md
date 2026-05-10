# DAX Measure Library

Paste these into Power BI (Modeling → New measure). Group them in a dedicated
"Measures" table for tidy navigation.

## Core: Median price

```DAX
Median Dwelling Price :=
AVERAGE ( fact_dwelling_values[median_dwelling_price_aud] )

Mean Dwelling Price :=
AVERAGE ( fact_dwelling_values[mean_dwelling_price_aud] )

Median Price (Latest Q) :=
CALCULATE (
    [Median Dwelling Price],
    LASTNONBLANK ( dim_date[quarter_label], [Median Dwelling Price] )
)
```

## Time intelligence

```DAX
Median Price YoY % :=
VAR _curr = [Median Dwelling Price]
VAR _prev =
    CALCULATE (
        [Median Dwelling Price],
        DATEADD ( dim_date[date], -4, QUARTER )
    )
RETURN DIVIDE ( _curr - _prev, _prev )

Median Price 5Y CAGR % :=
VAR _start =
    CALCULATE (
        [Median Dwelling Price],
        DATEADD ( dim_date[date], -20, QUARTER )
    )
VAR _end = [Median Dwelling Price]
RETURN DIVIDE ( _end, _start ) ^ ( 1 / 5 ) - 1
```

## Rental yield

```DAX
Gross Rental Yield % :=
AVERAGE ( fact_rent_yield[gross_rental_yield_pct] ) / 100

Median Weekly Rent :=
AVERAGE ( fact_rent_yield[median_weekly_rent_aud] )

Annual Rent Income :=
[Median Weekly Rent] * 52

Yield Rank :=
RANKX (
    ALL ( dim_state[state_code] ),
    [Gross Rental Yield %],,
    DESC
)
```

## Affordability (Demographia method)

```DAX
Price-to-Income Ratio :=
DIVIDE (
    [Median Dwelling Price],
    AVERAGE ( fact_household_income[median_annual_household_income_aud] )
)

Affordability Tier :=
SWITCH (
    TRUE (),
    [Price-to-Income Ratio] <= 3, "Affordable",
    [Price-to-Income Ratio] <= 4, "Moderately Unaffordable",
    [Price-to-Income Ratio] <= 5, "Seriously Unaffordable",
    "Severely Unaffordable"
)

Affordability Score (0–100) :=
VAR _pti = [Price-to-Income Ratio]
RETURN MAX ( 0, MIN ( 100, 100 - ( _pti - 3 ) * 10 ) )
```

## Lending volume

```DAX
New Loan Commitments ($M) :=
SUM ( fact_lending[new_loan_commitments_aud_m] )

Lending YoY % :=
VAR _curr = [New Loan Commitments ($M)]
VAR _prev =
    CALCULATE (
        [New Loan Commitments ($M)],
        DATEADD ( dim_date[date], -4, QUARTER )
    )
RETURN DIVIDE ( _curr - _prev, _prev )
```

## Cross-sectional helpers

```DAX
National Median Price :=
CALCULATE (
    [Median Dwelling Price],
    ALL ( dim_state )
)

State vs National Premium % :=
DIVIDE (
    [Median Dwelling Price] - [National Median Price],
    [National Median Price]
)
```

## Conditional formatting helpers

```DAX
Yield Color :=
SWITCH (
    TRUE (),
    [Gross Rental Yield %] >= 0.05, "#1B7F3A",
    [Gross Rental Yield %] >= 0.04, "#67A063",
    [Gross Rental Yield %] >= 0.03, "#F6B73C",
    "#C7472D"
)

Affordability Color :=
SWITCH (
    TRUE (),
    [Price-to-Income Ratio] <= 4, "#1B7F3A",
    [Price-to-Income Ratio] <= 5, "#67A063",
    [Price-to-Income Ratio] <= 7, "#F6B73C",
    "#C7472D"
)
```
