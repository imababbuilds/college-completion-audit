# Test Scores and College Outcomes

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
![ASVAB percentile by SAT and ACT score range](figures/asvab_by_test.png)

| Test | Spearman rho | n |
|---|---|---|
| SAT Math | 0.55 | 2,040 |
| SAT Verbal | 0.57 | 2,006 |
| ACT | 0.68 | 1,722 |

Higher SAT and ACT score ranges were generally associated with higher ASVAB
percentiles, though results varied widely within each range. The correlations
come from different groups of test takers and should not be used to rank the tests.

College completion results: in progress.

## How to Run
1. Clone this repository.
2. Install dependencies: `pip install pandas matplotlib scipy`
3. Create `data` and `figures` folders if they don't exist.
4. Save your NLSY97 download as `data/nlsy97.csv`.
5. Run `python src/clean.py`
6. Run `python src/analyze.py`

## Limitations
- The ASVAB is not an official IQ test.
- Only some respondents have SAT/ACT scores, so results may not represent everyone.
- Analyses are unweighted and do not account for the survey design.
- Some respondents have no usable 2023 degree information.
- The tests and education system have changed since these scores were collected.
- Associations do not show cause and effect.

## License
The code is released under the MIT License. The license does not cover NLSY97 data.