# Data Model

A classic star schema. Two dimensions (`dim_state`, `dim_date`) connect six fact
tables on `state_code` and `quarter_label`/`year`.

```
                    ┌──────────────┐
                    │   dim_date   │
                    │  PK: quarter │
                    └─────┬────────┘
                          │ 1
            ┌─────────────┼──────────────┬──────────────┐
            │             │              │              │
       ▼ *  │       ▼ *   │        ▼ *   │       ▼ *    │
  fact_rppi  fact_dwelling fact_rent_yield  fact_lending
                    │            │              │
                    │            │              │
                    └─── * state_code * ────────┘
                                 │
                          ┌──────┴───────┐
                          │  dim_state   │
                          │ PK: state    │
                          └──────────────┘
                                 │ 1
                          ┌──────┴────────┐
                          │ fact_household_income  (year)
                          │ fact_affordability     (quarter, state)
                          └───────────────┘
```

## Tables

| Table                    | Grain                    | Purpose                                    |
| ------------------------ | ------------------------ | ------------------------------------------ |
| `dim_state`              | state                    | State / territory + capital + population   |
| `dim_date`               | quarter                  | Calendar + fiscal year for slicers         |
| `fact_rppi`              | quarter × capital city   | ABS Residential Property Price Index       |
| `fact_dwelling_values`   | quarter × state          | Mean & median dwelling price (AUD)         |
| `fact_rent_yield`        | quarter × state          | Median weekly rent + gross rental yield    |
| `fact_household_income`  | year × state             | Median weekly & annual household income    |
| `fact_affordability`     | quarter × state          | Price-to-income ratio (Demographia method) |
| `fact_lending`           | quarter × state          | New housing loan commitments (ABS 5601)    |

## Relationships

| From → To                                    | Type        |
| -------------------------------------------- | ----------- |
| `fact_*[state_code]` → `dim_state[state_code]` | many-to-one |
| `fact_*[quarter_label]` → `dim_date[quarter_label]` | many-to-one |
| `fact_household_income[year]` → `dim_date[year]` | many-to-one |
| `fact_rppi[capital_city]` → `dim_state[capital_city]` | many-to-one |

All relationships single-direction. `dim_date[quarter_label]` is the time-
intelligence anchor; mark `dim_date` as a date table in Power BI (use `date`
column).
