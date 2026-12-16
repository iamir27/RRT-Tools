# Expiry Sweep — priority list (konsa formula sab se fit hai)

Din: 2026-12-14, 2026-12-15, 2026-12-16 · Basis: flip vs pichle din ka close · Farq = apna minus RRT (pp).

Offset ke baad = agar RRT har roz ek fixed farq se hata ke rakhta ho,
to woh farq hata ke score kaisa banta hai (offset test).

## S&P 500 (_SPX)

| Priority | Tareeqa | Label sahi | Aam farq | Rujhan | Offset ke baad label | Offset ke baad farq |
|---|---|---|---|---|---|---|
| 1 | 30 din tak | 3/3 | 0.64pp | -0.43pp | 3/3 | 0.52pp |
| 2 | 45 din tak | 3/3 | 0.73pp | -0.04pp | 3/3 | 0.74pp |
| 3 | 60 din tak | 3/3 | 0.75pp | -0.01pp | 3/3 | 0.75pp |
| 4 | pehli 20 expiry | 3/3 | 0.78pp | -0.58pp | 3/3 | 0.72pp |
| 5 | pehli 15 expiry | 3/3 | 0.81pp | -0.61pp | 3/3 | 0.74pp |
| 6 | 21 din tak | 3/3 | 0.81pp | -0.61pp | 3/3 | 0.74pp |
| 7 | 90 din tak | 3/3 | 0.83pp | +0.18pp | 3/3 | 0.77pp |
| 8 | 0DTE ke baghair pehli 5 | 3/3 | 0.90pp | -0.34pp | 3/3 | 0.94pp |
| 9 | 14 din tak | 3/3 | 0.92pp | -0.84pp | 3/3 | 0.73pp |
| 10 | pehli 10 expiry | 3/3 | 0.92pp | -0.84pp | 3/3 | 0.73pp |
| 11 | saari expiries | 3/3 | 0.92pp | +0.53pp | 3/3 | 0.74pp |
| 12 | 10 din tak | 3/3 | 0.94pp | -0.88pp | 3/3 | 0.75pp |
| 13 | pehli 8 expiry | 3/3 | 0.95pp | -0.89pp | 3/3 | 0.72pp |
| 14 | 7 din tak | 3/3 | 0.98pp | -0.96pp | 3/3 | 0.76pp |
| 15 | pehli 6 expiry | 3/3 | 0.98pp | -0.96pp | 3/3 | 0.76pp |
| 16 | pehli 5 expiry | 3/3 | 0.99pp | -0.97pp | 3/3 | 0.77pp |
| 17 | 5 din tak | 3/3 | 1.02pp | -0.95pp | 3/3 | 0.80pp |
| 18 | 0DTE ke baghair pehli 3 | 3/3 | 1.31pp | -0.66pp | 3/3 | 1.09pp |
| 19 | pehli 4 expiry | 3/3 | 1.33pp | -1.25pp | 3/3 | 0.91pp |
| 20 | 3 din tak | 3/3 | 1.33pp | -1.26pp | 3/3 | 0.91pp |
| 21 | 0DTE ke baghair pehli 2 | 3/3 | 1.49pp | -1.49pp | 3/3 | 0.22pp |
| 22 | 0DTE ke baghair pehli 1 | 3/3 | 1.59pp | -1.59pp | 3/3 | 0.42pp |
| 23 | 2 din tak | 3/3 | 1.96pp | -1.96pp | 3/3 | 0.14pp |
| 24 | pehli 3 expiry | 3/3 | 1.96pp | -1.96pp | 3/3 | 0.14pp |
| 25 | 1 din tak | 3/3 | 2.24pp | -2.24pp | 3/3 | 0.44pp |
| 26 | pehli 2 expiry | 3/3 | 2.24pp | -2.24pp | 3/3 | 0.44pp |
| 27 | 0 din tak | 3/3 | 2.42pp | -2.42pp | 3/3 | 0.41pp |
| 28 | pehli 1 expiry | 3/3 | 2.42pp | -2.42pp | 3/3 | 0.41pp |

## Nasdaq 100 (_NDX)

| Priority | Tareeqa | Label sahi | Aam farq | Rujhan | Offset ke baad label | Offset ke baad farq |
|---|---|---|---|---|---|---|
| 1 | saari expiries | 3/3 | 0.77pp | -0.25pp | 3/3 | 0.69pp |
| 2 | 90 din tak | 3/3 | 0.79pp | -0.60pp | 3/3 | 0.59pp |
| 3 | 45 din tak | 3/3 | 0.80pp | -0.78pp | 3/3 | 0.55pp |
| 4 | 60 din tak | 3/3 | 0.81pp | -0.78pp | 3/3 | 0.55pp |
| 5 | 30 din tak | 3/3 | 0.85pp | -0.74pp | 3/3 | 0.60pp |
| 6 | pehli 20 expiry | 3/3 | 0.88pp | -0.75pp | 3/3 | 0.63pp |
| 7 | pehli 15 expiry | 3/3 | 0.89pp | -0.68pp | 3/3 | 0.66pp |
| 8 | 21 din tak | 3/3 | 0.89pp | -0.67pp | 3/3 | 0.67pp |
| 9 | 14 din tak | 3/3 | 0.92pp | -0.70pp | 3/3 | 0.68pp |
| 10 | pehli 10 expiry | 3/3 | 0.92pp | -0.70pp | 3/3 | 0.68pp |
| 11 | 10 din tak | 3/3 | 0.93pp | -0.68pp | 3/3 | 0.70pp |
| 12 | pehli 8 expiry | 3/3 | 0.93pp | -0.68pp | 3/3 | 0.70pp |
| 13 | pehli 5 expiry | 3/3 | 0.97pp | -0.69pp | 3/3 | 0.74pp |
| 14 | 7 din tak | 3/3 | 0.97pp | -0.67pp | 3/3 | 0.75pp |
| 15 | pehli 6 expiry | 3/3 | 0.97pp | -0.67pp | 3/3 | 0.75pp |
| 16 | 5 din tak | 3/3 | 0.97pp | -0.69pp | 3/3 | 0.74pp |
| 17 | 0DTE ke baghair pehli 5 | 3/3 | 1.04pp | +0.36pp | 3/3 | 1.16pp |
| 18 | 0DTE ke baghair pehli 1 | 3/3 | 1.41pp | -1.41pp | 3/3 | 0.63pp |
| 19 | 1 din tak | 3/3 | 1.48pp | -1.48pp | 3/3 | 0.31pp |
| 20 | pehli 2 expiry | 3/3 | 1.48pp | -1.48pp | 3/3 | 0.31pp |
| 21 | 0DTE ke baghair pehli 3 | 2/3 | 0.75pp | -0.75pp | 3/3 | 0.31pp |
| 22 | pehli 4 expiry | 2/3 | 1.23pp | -1.23pp | 3/3 | 0.12pp |
| 23 | 3 din tak | 2/3 | 1.24pp | -1.24pp | 3/3 | 0.13pp |
| 24 | 2 din tak | 2/3 | 1.43pp | -1.43pp | 3/3 | 0.00pp |
| 25 | pehli 3 expiry | 2/3 | 1.43pp | -1.43pp | 3/3 | 0.00pp |
| 26 | 0 din tak | 2/3 | 1.53pp | -1.53pp | 3/3 | 0.37pp |
| 27 | pehli 1 expiry | 2/3 | 1.53pp | -1.53pp | 3/3 | 0.37pp |
| 28 | 0DTE ke baghair pehli 2 | 2/3 | 1.58pp | -1.58pp | 3/3 | 0.80pp |

## Gold (GLD proxy)

| Priority | Tareeqa | Label sahi | Aam farq | Rujhan | Offset ke baad label | Offset ke baad farq |
|---|---|---|---|---|---|---|
| 1 | 2 din tak | 3/3 | 0.13pp | +0.13pp | 3/3 | 0.13pp |
| 2 | pehli 3 expiry | 3/3 | 0.13pp | +0.13pp | 3/3 | 0.13pp |
| 3 | 1 din tak | 3/3 | 0.13pp | +0.08pp | 3/3 | 0.13pp |
| 4 | pehli 2 expiry | 3/3 | 0.13pp | +0.08pp | 3/3 | 0.13pp |
| 5 | 0 din tak | 3/3 | 0.15pp | +0.11pp | 3/3 | 0.11pp |
| 6 | pehli 1 expiry | 3/3 | 0.15pp | +0.11pp | 3/3 | 0.11pp |
| 7 | 21 din tak | 3/3 | 0.22pp | +0.22pp | 3/3 | 0.09pp |
| 8 | pehli 10 expiry | 3/3 | 0.22pp | +0.22pp | 3/3 | 0.09pp |
| 9 | 0DTE ke baghair pehli 2 | 3/3 | 0.25pp | +0.14pp | 3/3 | 0.21pp |
| 10 | 0DTE ke baghair pehli 1 | 3/3 | 0.30pp | +0.01pp | 3/3 | 0.30pp |
| 11 | pehli 4 expiry | 3/3 | 0.31pp | +0.31pp | 3/3 | 0.13pp |
| 12 | 3 din tak | 3/3 | 0.32pp | +0.32pp | 3/3 | 0.13pp |
| 13 | 14 din tak | 3/3 | 0.35pp | +0.35pp | 3/3 | 0.09pp |
| 14 | 10 din tak | 3/3 | 0.36pp | +0.36pp | 3/3 | 0.08pp |
| 15 | pehli 8 expiry | 3/3 | 0.36pp | +0.36pp | 3/3 | 0.08pp |
| 16 | pehli 5 expiry | 3/3 | 0.37pp | +0.37pp | 3/3 | 0.08pp |
| 17 | 7 din tak | 3/3 | 0.38pp | +0.38pp | 3/3 | 0.08pp |
| 18 | pehli 6 expiry | 3/3 | 0.38pp | +0.38pp | 3/3 | 0.08pp |
| 19 | 0DTE ke baghair pehli 3 | 3/3 | 0.38pp | +0.38pp | 3/3 | 0.23pp |
| 20 | 5 din tak | 3/3 | 0.39pp | +0.39pp | 3/3 | 0.08pp |
| 21 | 0DTE ke baghair pehli 5 | 3/3 | 0.49pp | +0.49pp | 3/3 | 0.14pp |
| 22 | 30 din tak | 2/3 | 0.66pp | +0.66pp | 2/3 | 0.57pp |
| 23 | saari expiries | 1/3 | 1.11pp | +1.11pp | 3/3 | 0.09pp |
| 24 | pehli 20 expiry | 1/3 | 1.49pp | +1.49pp | 3/3 | 0.06pp |
| 25 | 45 din tak | 1/3 | 1.59pp | +1.59pp | 3/3 | 0.06pp |
| 26 | 60 din tak | 1/3 | 1.59pp | +1.59pp | 3/3 | 0.06pp |
| 27 | 90 din tak | 1/3 | 1.63pp | +1.63pp | 3/3 | 0.06pp |
| 28 | pehli 15 expiry | 1/3 | 1.63pp | +1.63pp | 3/3 | 0.06pp |

## Teeno markets mila ke (main sources)

| Priority | Tareeqa | Label sahi | Aam farq | Rujhan | Offset ke baad label | Offset ke baad farq |
|---|---|---|---|---|---|---|
| 1 | 21 din tak | 9/9 | 0.64pp | -0.35pp | 9/9 | 0.68pp |
| 2 | pehli 10 expiry | 9/9 | 0.68pp | -0.44pp | 9/9 | 0.73pp |
| 3 | 14 din tak | 9/9 | 0.73pp | -0.40pp | 9/9 | 0.77pp |
| 4 | 10 din tak | 9/9 | 0.74pp | -0.40pp | 9/9 | 0.79pp |
| 5 | pehli 8 expiry | 9/9 | 0.75pp | -0.40pp | 9/9 | 0.79pp |
| 6 | 7 din tak | 9/9 | 0.78pp | -0.42pp | 9/9 | 0.82pp |
| 7 | pehli 6 expiry | 9/9 | 0.78pp | -0.42pp | 9/9 | 0.82pp |
| 8 | pehli 5 expiry | 9/9 | 0.78pp | -0.43pp | 9/9 | 0.83pp |
| 9 | 5 din tak | 9/9 | 0.79pp | -0.42pp | 9/9 | 0.84pp |
| 10 | 0DTE ke baghair pehli 5 | 9/9 | 0.81pp | +0.17pp | 9/9 | 0.79pp |
| 11 | 0DTE ke baghair pehli 1 | 9/9 | 1.10pp | -0.99pp | 8/9 | 0.73pp |
| 12 | 1 din tak | 9/9 | 1.28pp | -1.21pp | 7/9 | 0.88pp |
| 13 | pehli 2 expiry | 9/9 | 1.28pp | -1.21pp | 7/9 | 0.88pp |
| 14 | 30 din tak | 8/9 | 0.72pp | -0.17pp | 8/9 | 0.74pp |
| 15 | 0DTE ke baghair pehli 3 | 8/9 | 0.81pp | -0.34pp | 9/9 | 0.77pp |
| 16 | pehli 4 expiry | 8/9 | 0.96pp | -0.73pp | 8/9 | 0.88pp |
| 17 | 3 din tak | 8/9 | 0.97pp | -0.73pp | 8/9 | 0.89pp |
| 18 | 0DTE ke baghair pehli 2 | 8/9 | 1.11pp | -0.98pp | 8/9 | 0.88pp |
| 19 | 2 din tak | 8/9 | 1.17pp | -1.09pp | 7/9 | 0.81pp |
| 20 | pehli 3 expiry | 8/9 | 1.17pp | -1.09pp | 7/9 | 0.81pp |
| 21 | 0 din tak | 8/9 | 1.37pp | -1.28pp | 7/9 | 0.94pp |
| 22 | pehli 1 expiry | 8/9 | 1.37pp | -1.28pp | 7/9 | 0.94pp |
| 23 | saari expiries | 7/9 | 0.94pp | +0.46pp | 9/9 | 0.78pp |
| 24 | 45 din tak | 7/9 | 1.04pp | +0.26pp | 7/9 | 1.03pp |
| 25 | 60 din tak | 7/9 | 1.05pp | +0.26pp | 7/9 | 1.02pp |
| 26 | pehli 20 expiry | 7/9 | 1.05pp | +0.05pp | 7/9 | 1.05pp |
| 27 | 90 din tak | 7/9 | 1.08pp | +0.40pp | 7/9 | 0.98pp |
| 28 | pehli 15 expiry | 7/9 | 1.11pp | +0.11pp | 7/9 | 1.09pp |

## S&P alternative source (SPY ETF)

| Priority | Tareeqa | Label sahi | Aam farq | Rujhan | Offset ke baad label | Offset ke baad farq |
|---|---|---|---|---|---|---|
| 1 | saari expiries | 3/3 | 0.40pp | -0.28pp | 3/3 | 0.31pp |
| 2 | pehli 20 expiry | 3/3 | 0.42pp | -0.36pp | 3/3 | 0.29pp |
| 3 | 90 din tak | 3/3 | 0.69pp | -0.69pp | 3/3 | 0.26pp |
| 4 | pehli 15 expiry | 3/3 | 0.71pp | -0.71pp | 3/3 | 0.25pp |
| 5 | 60 din tak | 3/3 | 0.90pp | -0.90pp | 3/3 | 0.24pp |
| 6 | 0DTE ke baghair pehli 5 | 3/3 | 0.90pp | -0.90pp | 3/3 | 0.34pp |
| 7 | 45 din tak | 3/3 | 0.91pp | -0.91pp | 3/3 | 0.26pp |
| 8 | 30 din tak | 3/3 | 1.23pp | -1.23pp | 3/3 | 0.11pp |
| 9 | 0DTE ke baghair pehli 3 | 3/3 | 1.25pp | -1.25pp | 3/3 | 0.66pp |
| 10 | 21 din tak | 3/3 | 1.31pp | -1.31pp | 3/3 | 0.26pp |
| 11 | pehli 10 expiry | 3/3 | 1.31pp | -1.31pp | 3/3 | 0.26pp |
| 12 | 5 din tak | 3/3 | 1.56pp | -1.56pp | 3/3 | 0.32pp |
| 13 | pehli 5 expiry | 3/3 | 1.61pp | -1.61pp | 3/3 | 0.33pp |
| 14 | 7 din tak | 3/3 | 1.62pp | -1.62pp | 3/3 | 0.32pp |
| 15 | pehli 6 expiry | 3/3 | 1.62pp | -1.62pp | 3/3 | 0.32pp |
| 16 | 10 din tak | 3/3 | 1.64pp | -1.64pp | 3/3 | 0.31pp |
| 17 | pehli 8 expiry | 3/3 | 1.64pp | -1.64pp | 3/3 | 0.31pp |
| 18 | 14 din tak | 3/3 | 1.64pp | -1.64pp | 3/3 | 0.31pp |
| 19 | 3 din tak | 3/3 | 1.81pp | -1.81pp | 3/3 | 0.41pp |
| 20 | 0DTE ke baghair pehli 2 | 3/3 | 1.84pp | -1.84pp | 3/3 | 0.51pp |
| 21 | pehli 4 expiry | 3/3 | 1.86pp | -1.86pp | 3/3 | 0.44pp |
| 22 | 2 din tak | 3/3 | 2.25pp | -2.25pp | 3/3 | 0.24pp |
| 23 | pehli 3 expiry | 3/3 | 2.25pp | -2.25pp | 3/3 | 0.24pp |
| 24 | 0 din tak | 3/3 | 2.70pp | -2.70pp | 3/3 | 0.23pp |
| 25 | pehli 1 expiry | 3/3 | 2.70pp | -2.70pp | 3/3 | 0.23pp |
| 26 | 1 din tak | 3/3 | 2.73pp | -2.73pp | 3/3 | 0.32pp |
| 27 | pehli 2 expiry | 3/3 | 2.73pp | -2.73pp | 3/3 | 0.32pp |
| 28 | 0DTE ke baghair pehli 1 | 3/3 | 2.93pp | -2.93pp | 3/3 | 0.72pp |

## Nasdaq alternative source (QQQ ETF)

| Priority | Tareeqa | Label sahi | Aam farq | Rujhan | Offset ke baad label | Offset ke baad farq |
|---|---|---|---|---|---|---|
| 1 | 7 din tak | 3/3 | 0.22pp | +0.22pp | 3/3 | 0.25pp |
| 2 | pehli 6 expiry | 3/3 | 0.22pp | +0.22pp | 3/3 | 0.25pp |
| 3 | 5 din tak | 3/3 | 0.23pp | +0.23pp | 3/3 | 0.24pp |
| 4 | pehli 8 expiry | 3/3 | 0.23pp | +0.22pp | 3/3 | 0.24pp |
| 5 | 14 din tak | 3/3 | 0.23pp | +0.22pp | 3/3 | 0.25pp |
| 6 | pehli 5 expiry | 3/3 | 0.23pp | +0.23pp | 3/3 | 0.24pp |
| 7 | 10 din tak | 3/3 | 0.24pp | +0.24pp | 3/3 | 0.23pp |
| 8 | 3 din tak | 3/3 | 0.30pp | -0.24pp | 3/3 | 0.38pp |
| 9 | pehli 4 expiry | 3/3 | 0.30pp | -0.24pp | 3/3 | 0.38pp |
| 10 | 21 din tak | 3/3 | 0.38pp | +0.38pp | 3/3 | 0.20pp |
| 11 | pehli 10 expiry | 3/3 | 0.38pp | +0.38pp | 3/3 | 0.20pp |
| 12 | 30 din tak | 3/3 | 0.48pp | +0.48pp | 3/3 | 0.16pp |
| 13 | 60 din tak | 3/3 | 0.62pp | +0.62pp | 3/3 | 0.19pp |
| 14 | 45 din tak | 3/3 | 0.64pp | +0.64pp | 3/3 | 0.22pp |
| 15 | 2 din tak | 3/3 | 0.65pp | -0.62pp | 3/3 | 0.45pp |
| 16 | pehli 3 expiry | 3/3 | 0.65pp | -0.62pp | 3/3 | 0.45pp |
| 17 | pehli 15 expiry | 3/3 | 0.70pp | +0.70pp | 3/3 | 0.19pp |
| 18 | 0DTE ke baghair pehli 3 | 3/3 | 0.70pp | +0.25pp | 3/3 | 0.61pp |
| 19 | 90 din tak | 3/3 | 0.70pp | +0.70pp | 3/3 | 0.19pp |
| 20 | 0DTE ke baghair pehli 2 | 3/3 | 0.77pp | -0.27pp | 3/3 | 0.68pp |
| 21 | 0DTE ke baghair pehli 5 | 3/3 | 0.89pp | +0.89pp | 3/3 | 0.28pp |
| 22 | 0DTE ke baghair pehli 1 | 3/3 | 0.98pp | -0.98pp | 3/3 | 0.35pp |
| 23 | pehli 20 expiry | 3/3 | 1.17pp | +1.17pp | 3/3 | 0.21pp |
| 24 | 1 din tak | 3/3 | 1.19pp | -1.19pp | 3/3 | 0.32pp |
| 25 | pehli 2 expiry | 3/3 | 1.19pp | -1.19pp | 3/3 | 0.32pp |
| 26 | 0 din tak | 3/3 | 1.24pp | -1.24pp | 3/3 | 0.31pp |
| 27 | pehli 1 expiry | 3/3 | 1.24pp | -1.24pp | 3/3 | 0.31pp |
| 28 | saari expiries | 3/3 | 1.39pp | +1.39pp | 3/3 | 0.22pp |

