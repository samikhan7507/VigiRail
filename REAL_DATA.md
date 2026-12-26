# Real data results (MetroPT-3, UCI, CC BY 4.0)

Fit: 1 Feb to 15 Mar 2020. Alarm level: 16 to 31 Mar. Test: 1 Apr onwards. Four reported air leaks.

| Method | Caught | False alarms | Timing of first alarm |
|---|---|---|---|
| Rule: compressor load time | 4/4 | 6 | 0.7 to 1.3 h after the reported start |
| PCA reconstruction | 4/4 | 23 | two 14 h before, two 0.3 to 0.4 h after |
| Isolation forest | 1/4 | 2 | 34 h after the start |

## Read this before quoting the numbers
- The simple rule is the better detector on false alarms. PCA is only possibly earlier.
- PCA's two early alarms may be chance: with about one false alarm a week, some fall within 24 h of a failure.
  With a stricter alarm level (99.9th percentile) one of the two disappears.
- The rule's level was first 1.0, which can never be exceeded. It was capped at 0.99 after seeing that run,
  so the rule is not a fully blind test. The three methods were also compared on the test period.
- Four failures are too few to claim general accuracy.

## Reproduce
    cd backend
    pip install -r requirements-dev.txt
    python train_real.py path/to/metropt_1min.csv.gz
