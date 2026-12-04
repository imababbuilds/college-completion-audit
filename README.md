# College Completion Prediction & Fairness Audit

## Overview
This project explores how SAT and ACT scores relate to performance on the ASVAB,
a cognitive skills test, and how each relates to college completion. It uses
public data from the National Longitudinal Survey of Youth 1997 (NLSY97).

## Research Questions
1. How strongly are SAT/ACT score ranges associated with ASVAB math-verbal percentiles?
2. How is each measure associated with completing a bachelor's degree?

## Data
- **Source:** NLSY97, U.S. Bureau of Labor Statistics
- **Access:** [NLS Investigator](https://www.nlsinfo.org/investigator)
- **Sample:** 8,984 respondents born 1980-1984
- Data files are not included in this repository.

| Reference number | Variable |
|---|---|
| R0000100 | Respondent ID |
| R0536300 | Sex |
| R0536401, R0536402 | Birth month and year |
| R1204500 | Household income, 1997 survey |
| R1235800 | Sample type |
| R9829600 | ASVAB math-verbal percentile |
| U6356900 | Highest degree received (2023) |
| Z9033700, Z9033800 | Highest SAT math range and survey round |
| Z9033900, Z9034000 | Highest SAT verbal range and survey round |
| Z9034100, Z9034200 | Highest ACT range and survey round |

## Methods
- NLSY97 missing codes (-1 to -5) are treated as missing.
- SAT and ACT scores are ordered ranges, so Spearman correlation is used.
- College completion means a bachelor's degree or higher.

## Results

### Test scores and ASVAB percentiles
![ASVAB percentile by SAT and ACT score range](figures/asvab_by_test.png)

| Test | Spearman rho | n |
|---|---|---|
| SAT Math | 0.55 | 2,040 |
| SAT Verbal | 0.57 | 2,006 |
| ACT | 0.68 | 1,722 |

Higher SAT and ACT score ranges were generally associated with higher ASVAB
percentiles, though results varied widely within each range. The correlations
come from different groups of test takers and should not be used to rank the tests.

### College completion

Share with a bachelor's degree or higher, by SAT score range:

| SAT range | SAT Math | SAT Verbal |
|---|---|---|
| 200-300 | 12% (n=69) | 18% (n=57) |
| 301-400 | 37% (n=184) | 42% (n=166) |
| 401-500 | 53% (n=496) | 53% (n=507) |
| 501-600 | 71% (n=585) | 71% (n=599) |
| 601-700 | 71% (n=352) | 72% (n=358) |
| 701-800 | 72% (n=152) | 71% (n=124) |

By ACT score range:

| ACT range | Bachelor's or higher |
|---|---|
| 0-6 | 0% (n=2) |
| 7-12 | 14% (n=21) |
| 13-18 | 40% (n=358) |
| 19-24 | 61% (n=701) |
| 25-30 | 75% (n=382) |
| 31-36 | 85% (n=81) |

By ASVAB quartile:

| ASVAB quartile | Bachelor's or higher |
|---|---|
| 1 (lowest) | 6% (n=1,329) |
| 2 | 22% (n=1,329) |
| 3 | 42% (n=1,328) |
| 4 (highest) | 68% (n=1,329) |

SAT completion rates rose up to the 501-600 range, then stayed near 71%.
ACT and ASVAB rates rose with each higher group, although the two lowest
ACT groups are very small.

The ASVAB results include many people with no reported SAT or ACT score, so
its larger spread does not show that it predicts college completion better.

## Machine Learning: Prediction and Fairness Audit
Logistic regression predicting bachelor's completion from ASVAB percentile,
SAT/ACT score ranges and 1997 household income. Sex was excluded from the
model and used only for the audit.

**Held-out test set (n=1,309):** AUC 0.85, accuracy 79%, Brier score 0.145.

| Group | n | Actual rate | Predicted rate | Missed graduates |
|---|---|---|---|---|
| All | 1,309 | 32% | 32% | 40% |
| Female | 676 | 37% | 33% | 42% |
| Male | 633 | 28% | 32% | 38% |
| Low income | 344 | 15% | 17% | 65% |
| Middle income | 336 | 31% | 31% | 43% |
| High income | 301 | 50% | 52% | 23% |
| Income missing | 328 | 36% | 33% | 50% |

**Findings**
- Good overall calibration can hide large differences in errors between groups.
- In cross-validation, knowing only whether a score was reported (plus ASVAB)
  performed about as well as using the score ranges (AUC 0.843 vs. 0.845).
- The model was overconfident for the highest predicted probabilities.

Error rates use a 0.5 cutoff. Results are unweighted, have no confidence
intervals, and siblings may be split between training and test data.
This model should not be used to make decisions about people.

## How to Run
1. Clone this repository.
2. Install dependencies: `pip install -r requirements.txt`
3. Create `data` and `figures` folders if they don't exist.
4. Save your NLSY97 download as `data/nlsy97.csv`.
5. Run `python src/clean.py`
6. Run `python src/analyze.py`
7. Run `python src/model.py`

## Limitations
- The ASVAB is not an official IQ test.
- Only some respondents have SAT/ACT scores, so results may not represent everyone.
- Analyses are unweighted and do not account for the survey design.
- Some respondents have no usable 2023 degree information.
- The tests and education system have changed since these scores were collected.
- Associations do not show cause and effect.

## License
The code is released under the MIT License. The license does not cover NLSY97 data.