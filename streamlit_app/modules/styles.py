"""styles.py — injects the SkinAI visual identity (Bangladesh green/red) into Streamlit."""

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"]  { font-family: 'Inter', sans-serif; }

/* ---------- page chrome ---------- */
.stApp {
    background: linear-gradient(160deg, #00684c 0%, #014d39 100%);
}
[data-testid="stSidebar"] {
    background: rgba(0,0,0,0.22);
    border-right: 1px solid rgba(255,255,255,0.08);
}
[data-testid="stSidebar"] * { color: #f3f4f6 !important; }
header[data-testid="stHeader"] { background: rgba(0,0,0,0); }

/* ---------- typography on dark bg ---------- */
.stApp, .stApp p, .stApp label, h1, h2, h3 { color: #f3f4f6; }

/* ---------- card ---------- */
.skinai-card {
    background: #ffffff;
    color: #1f2937;
    border-radius: 18px;
    border: 3px solid #f42a41;
    padding: 22px 26px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.25);
    margin-bottom: 16px;
}
.skinai-card p, .skinai-card span, .skinai-card div { color: #1f2937; }
.skinai-card h2, .skinai-card h3, .skinai-card h4 { color: #111827; }

/* ---------- badges ---------- */
.badge {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 999px;
    font-size: 12.5px;
    font-weight: 600;
}
.badge-high     { background:#fee2e2; color:#b91c1c; border:1px solid #fca5a5; }
.badge-moderate { background:#fef3c7; color:#92400e; border:1px solid #fcd34d; }
.badge-low      { background:#d1fae5; color:#065f46; border:1px solid #6ee7b7; }

/* ---------- disclaimer banner ---------- */
.disclaimer {
    background:#fffbeb;
    border:1px solid #fde68a;
    color:#92400e;
    border-radius:12px;
    padding:12px 16px;
    font-size:13px;
    margin: 10px 0 16px 0;
}

/* ---------- metric tiles ---------- */
.metric-tile {
    background: rgba(0,0,0,0.22);
    border-radius: 18px;
    padding: 18px;
    text-align: center;
}
.metric-tile .label { font-size: 12px; letter-spacing: .08em; text-transform: uppercase; color: rgba(255,255,255,0.6); }
.metric-tile .value { font-size: 34px; font-weight: 800; color: #ffffff; margin-top: 4px; }

/* ---------- brand header ---------- */
.brand-title { font-size: 2.4rem; font-weight: 800; text-align:center; }
.brand-title .accent { color:#f42a41; }
.brand-sub { text-align:center; color:rgba(255,255,255,0.65); letter-spacing:.18em; text-transform:uppercase; font-size:13px; margin-bottom: 18px;}

/* ---------- buttons ---------- */
div.stButton > button {
    border-radius: 12px;
    font-weight: 600;
}
div.stButton > button[kind="primary"] {
    background-color: #f42a41;
    border: none;
}
div.stButton > button[kind="primary"]:hover { background-color: #d81c33; }

/* ---------- dataframe / inputs ---------- */
.stTextInput input, .stNumberInput input, .stTextArea textarea {
    border-radius: 10px !important;
}

footer.skinai-footer {
    text-align:center;
    color: rgba(255,255,255,0.35);
    font-size: 12px;
    margin-top: 40px;
}
</style>
"""


def risk_badge_class(risk: str) -> str:
    return {"High": "badge-high", "Moderate": "badge-moderate", "Low": "badge-low"}.get(risk, "badge-low")
