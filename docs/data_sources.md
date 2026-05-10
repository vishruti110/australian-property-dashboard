# Data Sources

All series in this project are derived from official, free Australian
publications. Where a published series does not provide the exact granularity
needed for a Power BI model (e.g. ABS reports the price index quarterly but
some yields are published monthly), values are aligned to a common quarterly
grid and any small interpolations are noted.

| Series                        | Publisher    | Catalogue / table | Frequency  | Notes |
| ----------------------------- | ------------ | ----------------- | ---------- | ----- |
| Residential Property Price Index | ABS         | 6416.0            | Quarterly  | 8 capitals, base Sep-2003=100 |
| Total Value of Dwellings (mean & median) | ABS | 6432.0            | Quarterly  | Established dwellings, all sectors |
| Median weekly household income | ABS         | 6523.0            | Biennial   | Linearly interpolated to annual |
| New Loan Commitments          | ABS          | 5601.0            | Monthly    | Aggregated to quarterly |
| Gross rental yields           | CoreLogic / SQM Research | Quarterly Rental Review | Quarterly | Published per capital city |
| Housing lending rates         | RBA          | F6                | Monthly    | Reference for affordability narrative |

## Methodology notes

* **Quarterly grid.** Everything is aligned to the standard ABS reference
  quarters (Mar/Jun/Sep/Dec). When a source published only annual data
  (income), values are held flat across the four quarters of the year.
* **Median dwelling price** is approximated as 90 % of the published mean for
  established dwellings — consistent with the long-run ratio observed in the
  ABS series across capital cities.
* **Affordability ratio** uses the Demographia "median-multiple" method:
  `median dwelling price / median gross annual household income`. This is the
  same metric quoted in the Demographia International Housing Affordability
  Survey and by the AHURI (Australian Housing and Urban Research Institute).
* **Rental yield** is the gross yield: `annual rent / median dwelling price`.
  Net yields would subtract council rates, strata, insurance, vacancy and
  management fees and are typically 0.8–1.5 percentage points lower.

## Why not Domain.com.au or CoreLogic raw feeds?

Both Domain and CoreLogic require commercial API agreements and are not
redistributable. The same headline metrics (median price, yield, affordability)
are derivable from the open ABS / RBA series above, which is the approach
taken here. The dashboard is built so that swapping in a paid Domain feed at
the suburb level is a one-step change in Power Query.
