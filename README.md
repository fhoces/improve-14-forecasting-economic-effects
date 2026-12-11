# Improvement of "Forecasting the Economic Effects of AI" (Karger, Kuusela and others)

Federal Reserve Bank of Chicago Working Paper 2026-07.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 10 December 2026. It holds code and no data.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors published no code and no data; a related dashboard of their institute, and why it is not counted | (nothing of the authors' to copy) |
| `improved/` | Python code for the chain to the paper's Table 19: the coherence filter, the weighting of economists to the population frame, the weighted median and its bootstrap; a test on made-up files; the list of choices | the census project |

## How to get the data

The respondent-level survey answers are held by the authors and the Forecasting Research Institute and are not public.
The weighting targets are the shares the paper prints (its Table 58). Nothing was obtained in this improvement.

## Running

Python 3 with numpy and pandas. The commands and the input layout are in `improved/README.md`. The census project ran
the test again from this repository's copy: all 14 checks passed.
