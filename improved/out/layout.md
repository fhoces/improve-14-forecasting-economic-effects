# Input layout

Two CSV files in one folder (for example inputs/), one row per record. Paper lines refer to the March 2026 working paper (Chicago Fed WP 2026-07), as text with page markers.

## respondents.csv

| column | type | meaning |
|---|---|---|
| participant_id | text | one per respondent |
| group | text | economist, ai_industry, ai_policy, superforecaster or public (lines 386 to 391) |
| in_population | true or false | result of the authors' population filter of experts (90 economists completed, 69 kept, lines 392 to 395; AI-based filter, lines 3072 to 3082). True for superforecasters and the public |
| experience_years | number | years of relevant experience (economists; Table 58, lines 15485 to 15512) |
| continent | text | North America, Europe, Asia or other (economists; Table 58, lines 15545 to 15565) |

## forecasts.csv

The forecasts after the participants' revisions (Appendix F.2, lines 15128 to 15139).

| column | type | meaning |
|---|---|---|
| participant_id | text | as above |
| outcome | text | gdp for question H.4.1 (lines 16189 to 16219); other outcomes by their own names |
| year | number | 2030 for the start of 2025 to the start of 2030; 2050 for 2045 to 2050 |
| condition | text | unconditional, slow, moderate, rapid |
| percentile | number | 10, 50 or 90 (10 and 90 only where asked) |
| value | number | the answer, in percent (annualized change for gdp) |

## Optional: frame.csv

The sampling frame (participants and non-participants) with experience_years and continent, to compute raking targets instead of the shares printed in Table 58.

## Rules applied, with paper lines

- Population filter: input column, lines 392 to 395 and 3072 to 3082.
- Flag 2 exclusion on the 50th percentile answers, per outcome and year: lines 15026 to 15038 and 15144 to 15151.
- Raking of economists on experience (0 to 10, 11 to 20, 21 and over) and continent (North America, Europe, other): lines 612 to 619, 15401 to 15422, Table 58.
- Weighted median per percentile: lines 631 to 632.
- Percentile bootstrap, 3,000 resamples, IQR, n: Table 19 note, line 7535.
