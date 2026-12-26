# VigiRail

Railway asset health dashboard with failure-risk scoring, plus an anomaly detection study on real metro train data.

**Live app:** https://vigirail.onrender.com (free hosting, so the first load can take about a minute)

## Screenshots
![Sign in](docs/screenshots/login.png)
![Overview](docs/screenshots/overview.png)
![Live sensors and bogie status](docs/screenshots/sensors.png)
![Results on real data](docs/screenshots/real-data.png)
![System status](docs/screenshots/system.png)

## What it does
- Live dashboard for 7 train services with health score, alerts, history and reports.
- Random Forest risk scoring with safety rules: one sensor over its limit always raises danger.
- Role-based access (Admin, Engineer, Operator, Inspector) with password and Google sign-in.
- Installable on phone and laptop.

## Results on real data
MetroPT-3 (UCI, CC BY 4.0), tested on April 2020 onwards against 4 reported air leaks.

| Method | Caught | False alarms |
|---|---|---|
| Rule: compressor load time | 4/4 | 6 |
| PCA reconstruction | 4/4 | 23 |
| Isolation forest | 1/4 | 2 |

The simple rule was more reliable than the ML methods. Four failures are too few to claim early prediction. See [REAL_DATA.md](REAL_DATA.md).

## Limitations
- The live dashboard uses synthetic sensor data and illustrative thresholds.
- History and alerts are kept in memory and reset on restart.
- "Next service" is a rough heuristic, not a trained estimate.

## Tech stack
Python, FastAPI, scikit-learn, React, Vite, Chart.js, Docker, Render.

## Run and deploy
See [SETUP.md](SETUP.md).

## Author
Sami

Email: samikhan57705@gmail.com

LinkedIn: [samikhan07](https://linkedin.com/in/samikhan07)

GitHub: [samikhan7507](https://github.com/samikhan7507)

## License
See [LICENSE](LICENSE).
