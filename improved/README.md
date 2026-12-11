# Forecasting the Economic Effects of AI: code for Table 19, written from the paper

Karger, Kuusela, Abaluck, Bryan, Halperin, Jones, Murphy, Trammell, Reynolds, Mayland, Viswanathan, Mittal, Ceppas de Castro, Rosenberg and Tetlock, "Forecasting the Economic Effects of AI", Federal Reserve Bank of Chicago Working Paper 2026-07 (March 2026; NBER Working Paper 35046; revised 2026-05-20 on the Forecasting Research Institute's site with no change to the numbers used here).

The authors published no code and no data. This folder holds code written from the paper's text by the coordinating agent's implementer (2026-12-10) for the paper's main result: the economists' weighted median forecast of annualized US real GDP growth from the start of 2025 to the start of 2030, printed as 2.5 percent (Table 19, Economists, unconditional, 50th percentile, n = 66; Figure 6). The code has not been run on the survey data, which only the authors hold. It was tested on tiny made-up files only.

## Scripts (code/)

| script | what it does | paper |
|---|---|---|
| common.py | reads inputs, the weighted median and quantiles | lines 631 to 632 |
| 01_flag2.py | keeps respondents in the population (input column), applies the Flag 2 exclusion per participant, outcome and year | Appendix F.1 and F.3 |
| 02_weights.py | raking weights for economists on experience and continent to the frame shares of Table 58 | Appendix G.1, Table 58 |
| 03_table19.py | weighted median, bootstrap interval, IQR and n per group, condition and percentile, in Table 19's layout | Section 2.3, Table 19 |

## Input layout

See out/layout.md. Put respondents.csv and forecasts.csv in inputs/.

## How to run

```
cd code
python3 01_flag2.py --in ../inputs --out ../out/step1
python3 02_weights.py --in ../out/step1 --out ../out/step2
python3 03_table19.py --flag2 ../out/step1 --weights ../out/step2 --out ../out/step3 --outcome gdp --year 2030
```

The main output is out/step3/table_gdp_2030.csv, row scenario unconditional, percentile 50, group Economists. Match rule: it rounds to the printed 2.5, or lies within 4 percent of it.

## Switches

| switch | default | alternative | paper |
|---|---|---|---|
| 01 --incomplete | keep a cell lacking one of the four 50th percentile answers | drop it | not stated |
| 01 --invalid | keep answers of -100 (question invalid) | drop them | line 16215 |
| 02 --frame | targets printed in Table 58 | targets from a frame file | lines 15485 to 15565 |
| 03 --rule | lower median at an exact half-weight tie | midpoint | lines 631 to 632 |
| 03 --total | Total column with one vote each | economists' weights rescaled to mean one | not stated |
| 03 --resamples, --seed | 3,000, 20261210 | any | line 7535 |

Every choice the paper does not settle is in out/choices.tsv (choice, options, chosen, why, paper line).

## Test

`python3 test/run_test.py` writes made-up files (first line "MADE UP, FOR EXECUTION ONLY") to a temporary folder, runs the three scripts with default and alternative switches, checks a planted Flag 2 case, the raking margins and a planted weighted median, deletes the outputs, and writes only "passed" or "failed" lines to test/RESULT.txt. No number from the made-up files is kept or reported.

## How to get the inputs

The survey responses, the respondents' characteristics, the result of the population filter and the sampling frame are held by the authors (the Forecasting Research Institute and the Federal Reserve Bank of Chicago). They are not public; the paper prints no access terms. Only the authors can grant access. Python 3 with pandas and numpy is enough; the authors used the Weightipy library (version 0.4.2) for raking, which is not needed here.

## Context, not the authors' package

The Forecasting Research Institute publishes a dashboard on the same survey (github.com/forecastingresearch/automated-forecasting-monorepo, folder dashboards/eeai, MIT licence, read at commit 59790d98 on 2026-12-10). It computes weighted medians for superforecasters and a pooled panel from a private warehouse, and publishes those cell summaries. It has no economists group, no raking, no coherence filter and no respondent data, and the project lead ruled on 2026-12-10 that it is not the authors' code for this paper. Its median convention (the lower median at an exact half-weight tie) is the default here, as a sourced choice. Compared at the gate with the paper's Tables 19 and 20, its respondent counts equal the paper's (35 superforecasters and 443 in all for 2030; 432 in all for 2050). Its values equal the paper's in seven of eleven cells. Four differ: superforecasters, rapid, 50th percentile, 2030 (3.7 in the paper, 3.8 on the dashboard), and the Total column for 2050, unconditional 50th percentile (2.8 against 2.9), rapid 10th (1.6 against 2.2) and rapid 50th (4.0 against 4.5). The dashboard weights superforecasters, while the paper says only economists are reweighted. The gate files are kept apart from this code.
