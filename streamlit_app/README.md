# 🇧🇩 SkinAI — Skin Cancer Detection System (Streamlit Edition)

A complete Streamlit rebuild of the original Next.js + MySQL prototype —
same features, one deployable app, zero external services required.

> ⚠️ **Academic prototype.** The "AI analysis" is a scripted demo
> classifier (see `modules/diagnosis.py`), not a trained medical model.
> Every result is clearly labeled as a non-diagnostic simulation. Do not
> present this app as a real diagnostic tool.

## ✨ Features

| Feature | Description |
|---|---|
| 🔐 Auth | bcrypt-hashed login, Doctor & Patient roles |
| 🔬 Scan | Image upload + simulated dermoscopy classification |
| 💾 Storage | SQLite (`skin_db.sqlite`) — same schema as the original MySQL DB |
| 📋 Reports | Filterable report list, CSV export, doctor notes |
| 👥 Patients | Doctor patient registry / Patient self-profile form |
| 📊 Statistics | Plotly bar + pie charts, live metric tiles (Doctor only) |

## 🚀 Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Demo credentials: `admin / 1234` (Doctor) · `patient01 / 1234` (Patient)

## ☁️ Deploy to Streamlit Community Cloud

1. Push this folder to a GitHub repo.
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app** → pick the repo/branch → entrypoint `app.py`.
3. Deploy. No environment variables or external DB needed for the demo.

> **Note on persistence:** Streamlit Cloud's filesystem is ephemeral — the
> SQLite file resets on redeploy/restart. For a real multi-user deployment,
> point `modules/db.py` at a managed Postgres/MySQL instance (e.g. via
> SQLAlchemy) instead of the local SQLite file; every other module is
> already isolated from the storage layer, so only `db.py` needs to change.

## 📁 Project structure

```
streamlit_app/
├── app.py                 # UI + routing (login, scan, reports, patients, stats)
├── modules/
│   ├── db.py               # SQLite schema + CRUD (swap for real DB in prod)
│   ├── auth.py              # bcrypt hashing + login
│   ├── diagnosis.py         # scripted demo classifier + disclaimer text
│   └── styles.py            # Bangladesh green/red theme CSS
├── .streamlit/config.toml  # Streamlit theme
├── requirements.txt
└── skin_db.sqlite          # created automatically on first run
```

## 🔐 Security notes

- Passwords are bcrypt-hashed, including the seeded demo accounts (no
  plaintext fallback, unlike the original prototype).
- This is a single-tenant demo: anyone with the demo credentials sees the
  same shared report/patient data. Add per-row access checks before any
  real multi-clinic use.

## 📄 License

IIUC Research Project — Academic use only.
