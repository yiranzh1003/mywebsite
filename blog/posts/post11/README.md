# Blog 11 · A two-year Treasury yield shock and U.S. equity risk

Open Blog11.html offline. For Quarto listings keep results/responses.png relative to Blog11.qmd. Commands below run from this directory with Python 3.12 and Quarto CLI 1.11.9.

```sh
python -m pip install numpy==2.3.5 scipy==1.17.0 pandas==3.1.2 matplotlib==3.10.8 arviz==0.22.0
python code/model.py
python code/figure.py
quarto render Blog11.qmd
```

## Inputs

data/monthly.csv contains 106 observations from Dec 2016 through Sep 2025. The sample starts with the first available month in the downloaded S&P 500 window and ends before the missing October CPI. Use the included snapshot for replication. Optional code/data.py retrieves FRED table pages and selects each series’ last available observation per month. Revisions and the rolling S&P history can change or truncate future downloads.

- [INDPRO](https://fred.stlouisfed.org/series/INDPRO) and [CPIAUCSL](https://fred.stlouisfed.org/series/CPIAUCSL) are seasonally adjusted monthly indexes from the Federal Reserve Board and BLS.
- [DGS2](https://fred.stlouisfed.org/series/DGS2) is the Treasury two-year constant maturity yield in percent.
- [SP500](https://fred.stlouisfed.org/series/SP500) and [NASDAQ100](https://fred.stlouisfed.org/series/NASDAQ100) are closing price indexes from S&P Dow Jones Indices and Nasdaq. Source rights remain with the providers.

## Model and results

The model uses 100 times log differences except for percentage-point changes in DGS2. Standardize each change series using the sample mean and population standard deviation. With two monthly lags, 103 observations enter the conditional Gaussian likelihood. Independent zero-mean normal priors give the intercept and lag blocks standard deviations 1, 0.30 and 0.15. The inverse-Wishart covariance prior has 7 degrees of freedom and identity scale. Four Gibbs chains use seeds 6400–6403, dispersed initial covariances, 500 warm-up and 2,000 retained iterations each.

For every draw, rescale the yield column of the lower Cholesky factor to +0.25 percentage point on impact. Propagate changes through both lags and accumulate within draws. No further shocks enter. Results in results/baseline.csv follow the series order above. results/yield_last.csv places DGS2 after both indexes and forces zero equity impact in month zero. Both use the same posterior draws. Output and CPI respond with a lag to yield shocks in both specifications. Monthly timing and revised macro data limit causal interpretation.

The low, median and high columns are the 5th, 50th and 95th percentiles at each horizon. prob_negative is the fraction strictly below zero. The gap is Nasdaq-100 minus S&P 500 in log percentage points. Its median can differ from the difference of marginal medians. results/responses.png plots the baseline. The article reports rounded snapshot values.

results/diagnostics.csv contains ArviZ rank-normalized split R-hat, effective sample sizes and Monte Carlo errors for 55 coefficients stacked by equation, 15 lower-triangle covariance terms, baseline responses at months 1–12 and the three nonconstant equity responses on impact. Response index 0 denotes month 1. Series index 5 is the gap.
