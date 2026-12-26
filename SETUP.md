# VigiRail setup

## Run on your laptop (Python 3.12, Node 20+)
Terminal 1:

    cd backend
    python -m venv .venv
    .venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
    pip install -r requirements-dev.txt
    uvicorn app.main:app --reload

Terminal 2:

    cd frontend
    npm install
    npm run dev

Open http://localhost:5173. Admin login is read from `backend/.env`.
On a phone on the same Wi-Fi, open `http://<laptop-ip>:5173`.

## Deploy on Render (free)
1. Push this folder to GitHub. `.env` is git-ignored; if you upload by drag and drop, delete it first.
2. Render > New > Blueprint > pick the repo. It creates `vigirail-api` (backend) and `vigirail` (frontend).
3. Enter VIGIRAIL_ADMIN_EMAIL and VIGIRAIL_ADMIN_PASSWORD (use a long, new password).
4. If Render gives the backend a different URL than https://vigirail-api.onrender.com, replace it in
   `render.yaml` and `.github/workflows/keep-awake.yml`, then push.

## Google login
1. Google Cloud Console > APIs & Services > Credentials > Create OAuth client ID > Web application.
2. Authorised JavaScript origins: your frontend URL and http://localhost:5173.
3. Put the client ID in VIGIRAIL_GOOGLE_CLIENT_ID (Render, or backend/.env).

Google users get the view-only Inspector role.

## Install as an app
Open the live link. Android/laptop Chrome or Edge: press "Install VigiRail app".
iPhone: Safari > Share > Add to Home Screen.

## Fast opening
Free Render backends sleep when idle. `keep-awake.yml` pings every 10 minutes (GitHub may delay runs).

## Checks
    cd backend && pytest && python evaluate.py
    cd frontend && npm test && npm run build

## Honest limits (say these in interviews)
- The live dashboard uses synthetic data; the Real data page uses MetroPT-3 (see REAL_DATA.md).
- History, alerts and Google users are held in memory and reset on restart.
- Next step: test on more failure events and add a database.

## Real data
See REAL_DATA.md for results and how to retrain. The app shows them on the Real data page.
