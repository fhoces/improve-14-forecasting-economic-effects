# Improvement report: Forecasting the Economic Effects of AI

| | |
|---|---|
| Study | Forecasting the Economic Effects of AI |
| Authors | Ezra Karger, Otto Kuusela, Jason Abaluck, Kevin Bryan, Basil Halperin, Todd Jones and nine others (Forecasting Research Institute and others), 2026 |
| Version used | Federal Reserve Bank of Chicago Working Paper 2026-07; the revision of 20 May 2026 changes nothing on the chain to the main output |
| Census score before | 3 of 7: method described in detail, no code or data published |
| Census score after | 4 of 7: code written by the census project, not run on the survey; marks "our code" and "inputs as printed" (the weighting targets) |
| Date | 10 December 2026 |
| Done by | Claude Opus 5.5 (search, plan, code and checks), under the census project's improvement protocol |
| Cost | 5.02 dollars at list prices (search, plan, code and checks) |

## 1. Summary
The paper surveys economists, AI experts, superforecasters and the public on the economic effects of AI. Its main
output is the economists' weighted median forecast of US real GDP growth for 2025 to 2029: 2.5 percent (Table 19). The
authors published neither the answers nor code. This repository adds Python code for the whole chain from the answers
to Table 19. The study moves from 3 to 4 of 7: code now exists, though it cannot be run until the answers are shared.

## 2. What the authors published
The paper only. A dashboard of the authors' institute uses the same survey but does not reach the main output, and was
ruled not to count. See `original/README.md`.

## 3. What was improved
Three scripts: the coherence filter the paper describes (its only stated exclusion), the weighting of economists to the
frame shares the paper prints, and the weighted medians with a bootstrap of 3,000 resamples, laid out as Table 19.

## 4. How it was checked
Nothing can be compared with the paper: the answers are private. A test on made-up files with planted cases passed all
14 checks: a planted incoherent answer is dropped for its question and year only, the weighting reaches the printed
margins, and a planted weighted median comes back. The census project ran the test again from this repository's copy.
No number from the made-up files is kept.

## 5. What it does not do
It does not reproduce Table 19. One gap in the paper is recorded: the general public falls from 401 completers to 295
in Table 19, more than the coherence filter explains; the economists' cell (69 to 66) fits the filter, so the main
output is not affected.

## 6. Choices the paper does not state
All 16 in `improved/out/choices.tsv`. The main ones: the median at an exact half-weight tie (the lower one, as in the
institute's dashboard; a switch gives the midpoint); the Total column with one vote per respondent (a switch applies
the economists' weights); weights fixed in each bootstrap resample; our own raking code in place of the package the
paper names, with no trimming; the printed targets, which sum to 101, rescaled to 100.

## 7. How to get the data
The survey answers are the authors'. The repository holds no data.

## 8. How to run it
Python 3; the commands are in `improved/README.md`.

## 9. Files
`original/README.md`: what the authors published. `improved/code/`: the scripts. `improved/out/`: the input layout and
the choices. `improved/test/`: the test on made-up files.
