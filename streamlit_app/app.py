"""
app.py — SkinAI: Skin Cancer Detection System (Streamlit edition)

A from-scratch Streamlit rebuild of the original Next.js + MySQL prototype.
Same features (auth, dermoscopy "scan", reports, patient profiles, doctor
analytics) — now as a single deployable app with zero external services.

Run locally:
    pip install -r requirements.txt
    streamlit run app.py

Demo credentials: admin / 1234 (Doctor) · patient01 / 1234 (Patient)
"""

import io
from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from PIL import Image

from modules import db
from modules.auth import login as do_login
from modules.diagnosis import DISCLAIMER, simulate_analysis
from modules.styles import CUSTOM_CSS, risk_badge_class

st.set_page_config(
    page_title="SkinAI — Skin Cancer Detection System",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed",
)
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
db.init_db()

# ----------------------------------------------------------------- state ---
if "user" not in st.session_state:
    st.session_state.user = None
if "tab" not in st.session_state:
    st.session_state.tab = "scan"
if "diag" not in st.session_state:
    st.session_state.diag = None
if "saved" not in st.session_state:
    st.session_state.saved = False


def card_open():
    st.markdown('<div class="skinai-card">', unsafe_allow_html=True)


def card_close():
    st.markdown("</div>", unsafe_allow_html=True)


# ============================================================== LOGIN ======
def render_login():
    st.markdown(
        '<div class="brand-title">🇧🇩 Skin<span class="accent">AI</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="brand-sub">Dermatology Detection System</div>',
        unsafe_allow_html=True,
    )

    _, mid, _ = st.columns([1, 1.1, 1])
    with mid:
        card_open()
        st.markdown("##### Access Portal")
        username = st.text_input("Username / ID", placeholder="Enter username")
        password = st.text_input("Access Token", type="password", placeholder="••••••••")

        c1, c2 = st.columns(2)
        doctor_clicked = c1.button("🩺 Doctor", use_container_width=True, type="primary")
        patient_clicked = c2.button("🧑 Patient", use_container_width=True, type="primary")

        if doctor_clicked or patient_clicked:
            role = "Doctor" if doctor_clicked else "Patient"
            user = do_login(username, password, role)
            if user:
                st.session_state.user = user
                st.session_state.tab = "scan"
                st.rerun()
            else:
                st.error("Invalid credentials")

        st.markdown(
            '<p style="text-align:center;color:#9ca3af;font-size:12px;margin-top:10px;">'
            "Demo credentials: admin / 1234 (Doctor) · patient01 / 1234 (Patient)</p>",
            unsafe_allow_html=True,
        )
        card_close()

    st.markdown(
        '<footer class="skinai-footer">SkinAI v2.0 (Streamlit) · IIUC Research Project — '
        "Academic use only</footer>",
        unsafe_allow_html=True,
    )


# =========================================================== SIDEBAR =======
def render_sidebar():
    user = st.session_state.user
    is_doctor = user["role"] == "Doctor"

    with st.sidebar:
        st.markdown(
            '<div style="font-size:1.6rem;font-weight:800;">Skin<span style="color:#f42a41;">AI</span></div>'
            f'<div style="font-size:12px;opacity:.6;margin-bottom:18px;">{user["role"]}: {user["username"]}</div>',
            unsafe_allow_html=True,
        )

        nav_items = [("scan", "🔬 Scan Image"), ("records", "📋 Reports")]
        nav_items.append(("patients", "👥 Patients" if is_doctor else "📝 My Profile"))
        if is_doctor:
            nav_items.append(("stats", "📊 Statistics"))

        for key, label in nav_items:
            active = st.session_state.tab == key
            if st.button(label, key=f"nav_{key}", use_container_width=True,
                         type="primary" if active else "secondary"):
                st.session_state.tab = key
                st.session_state.diag = None
                st.session_state.saved = False
                st.rerun()

        st.markdown("<div style='flex:1'></div>", unsafe_allow_html=True)
        st.divider()
        if st.button("← Logout", use_container_width=True):
            st.session_state.user = None
            st.session_state.tab = "scan"
            st.rerun()


# ========================================================== SCAN TAB =======
def render_scan(user):
    st.title("Dermoscopy Analysis")
    st.caption("Upload a skin lesion image for a simulated AI-style classification.")

    uploaded = st.file_uploader("Upload JPG / PNG", type=["jpg", "jpeg", "png"], label_visibility="collapsed")

    if uploaded:
        image_bytes = uploaded.getvalue()
        st.image(Image.open(io.BytesIO(image_bytes)), width=380)

        if st.session_state.diag is None:
            if st.button("🔍 Run AI Analysis", type="primary"):
                with st.spinner("⏳ Analysing…"):
                    import time
                    time.sleep(1.2)
                    result, confidence = simulate_analysis(image_bytes)
                    st.session_state.diag = result
                    st.session_state.confidence = confidence
                    st.session_state.image_name = uploaded.name
                    st.session_state.saved = False
                st.rerun()

    diag = st.session_state.diag
    if diag:
        card_open()
        c1, c2 = st.columns([3, 1])
        with c1:
            st.markdown(
                '<p style="text-transform:uppercase;letter-spacing:.1em;font-size:11px;color:#9ca3af;">Diagnosis</p>'
                f'<h2 style="color:#f42a41;margin-top:-6px;">{diag["type"]}</h2>',
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                f'<div style="text-align:right;margin-top:18px;">'
                f'<span class="badge {risk_badge_class(diag["risk"])}">{diag["risk"]} Risk</span></div>',
                unsafe_allow_html=True,
            )
        st.markdown(f"**Observed symptoms:** {diag['symptoms']}")
        st.markdown(f"**Confidence:** {st.session_state.confidence}")
        st.markdown(f'<div class="disclaimer">{DISCLAIMER}</div>', unsafe_allow_html=True)

        if not st.session_state.saved:
            if st.button("💾 Save Report to DB", type="primary"):
                patient = db.get_patient_by_user(user["id"]) if user["role"] == "Patient" else None
                db.insert_report(
                    patient_name=(patient["full_name"] if patient and patient["full_name"] else user["username"]),
                    diagnosis=diag["type"],
                    confidence=st.session_state.confidence,
                    risk_level=diag["risk"],
                    symptoms_noted=diag["symptoms"],
                    image_filename=st.session_state.get("image_name"),
                    patient_id=patient["id"] if patient else None,
                )
                st.session_state.saved = True
                st.rerun()
        else:
            st.success("✅ Report saved successfully.")
        card_close()


# ======================================================= RECORDS TAB =======
def render_records():
    st.title("Analysis Reports")
    reports = db.get_reports()

    if not reports:
        st.info("No reports yet. Run a scan to generate one.")
        return

    df = pd.DataFrame(reports)
    f1, f2 = st.columns(2)
    diag_filter = f1.multiselect("Filter by diagnosis", sorted(df["diagnosis"].unique()))
    risk_filter = f2.multiselect("Filter by risk level", sorted(df["risk_level"].unique()))
    if diag_filter:
        df = df[df["diagnosis"].isin(diag_filter)]
    if risk_filter:
        df = df[df["risk_level"].isin(risk_filter)]

    st.download_button(
        "⬇️ Export CSV", df.to_csv(index=False).encode("utf-8"),
        file_name="skinai_reports.csv", mime="text/csv",
    )

    for _, r in df.iterrows():
        card_open()
        c1, c2 = st.columns([3, 1])
        with c1:
            st.markdown(f"**{r['patient_name']}**")
            symptoms = (r["symptoms_noted"] or "")[:90]
            st.caption(f"{symptoms}…")
            st.caption(str(r["analysis_date"]))
        with c2:
            st.markdown(
                f'<div style="text-align:right;"><span style="font-weight:700;color:#f42a41;">{r["diagnosis"]}</span><br>'
                f'<span class="badge {risk_badge_class(r["risk_level"])}">{r["risk_level"]}</span><br>'
                f'<span style="font-size:12px;color:#9ca3af;">Conf: {r["confidence"]}</span></div>',
                unsafe_allow_html=True,
            )
        if st.session_state.user["role"] == "Doctor":
            with st.expander("🩺 Doctor notes"):
                note = st.text_area(
                    "Notes", value=r.get("doctor_notes") or "", key=f"note_{r['id']}", label_visibility="collapsed"
                )
                if st.button("Save notes", key=f"savenote_{r['id']}"):
                    db.update_report_notes(r["id"], note)
                    st.success("Notes updated.")
        card_close()


# ====================================================== PATIENTS TAB =======
def render_patients(user):
    if user["role"] == "Doctor":
        st.title("Registered Patients")
        patients = db.get_all_patients()
        if not patients:
            st.info("No patients yet.")
            return
        df = pd.DataFrame(patients)
        st.download_button(
            "⬇️ Export CSV", df.to_csv(index=False).encode("utf-8"),
            file_name="skinai_patients.csv", mime="text/csv",
        )
        for _, p in df.iterrows():
            card_open()
            c1, c2 = st.columns([3, 1])
            with c1:
                st.markdown(f"**{p['full_name'] or p['username']}**")
                st.caption(f"Age: {p['age'] or '—'} · {p['phone'] or '—'}")
                st.caption(p["email"] or "—")
            with c2:
                st.markdown(
                    f'<p style="text-align:right;font-size:12px;color:#9ca3af;">{p["registered_at"]}</p>',
                    unsafe_allow_html=True,
                )
            card_close()
    else:
        st.title("My Profile")
        existing = db.get_patient_by_user(user["id"]) or {}
        card_open()
        full_name = st.text_input("Full name", value=existing.get("full_name") or "")
        age = st.number_input("Age", min_value=0, max_value=120, value=int(existing.get("age") or 0))
        phone = st.text_input("Phone", value=existing.get("phone") or "")
        email = st.text_input("Email", value=existing.get("email") or "")
        address = st.text_area("Address", value=existing.get("address") or "")
        if st.button("Submit to Doctor", type="primary"):
            db.upsert_patient(user["id"], full_name, age or None, phone, email, address)
            st.success("Profile submitted to doctor!")
        card_close()


# ========================================================== STATS TAB ======
def render_stats():
    st.title("Analytics Overview")
    reports = db.get_reports()
    patients = db.get_all_patients()
    df = pd.DataFrame(reports)

    total = len(df)
    high_risk = int((df["risk_level"] == "High").sum()) if total else 0

    m1, m2, m3 = st.columns(3)
    for col, label, value in [
        (m1, "Total Reports", total),
        (m2, "High Risk", high_risk),
        (m3, "Patients", len(patients)),
    ]:
        col.markdown(
            f'<div class="metric-tile"><div class="label">{label}</div>'
            f'<div class="value">{value}</div></div>',
            unsafe_allow_html=True,
        )

    if total == 0:
        st.info("No data yet — run some scans to populate analytics.")
        return

    counts = df["diagnosis"].value_counts()
    colors = {"Melanoma": "#f42a41", "Basal Cell Carcinoma": "#f59e0b", "Benign Nevus": "#10b981"}

    st.write("")
    c1, c2 = st.columns(2)
    with c1:
        card_open()
        st.markdown("###### Diagnoses by Type")
        fig = go.Figure(go.Bar(
            x=counts.index, y=counts.values,
            marker_color=[colors.get(k, "#6b7280") for k in counts.index],
        ))
        fig.update_layout(height=260, margin=dict(l=10, r=10, t=10, b=10),
                           paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)
        card_close()
    with c2:
        card_open()
        st.markdown("###### Distribution")
        fig2 = go.Figure(go.Pie(
            labels=counts.index, values=counts.values,
            marker_colors=[colors.get(k, "#6b7280") for k in counts.index],
        ))
        fig2.update_layout(height=260, margin=dict(l=10, r=10, t=10, b=10),
                            paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig2, use_container_width=True)
        card_close()


# =================================================================== MAIN ==
if st.session_state.user is None:
    render_login()
else:
    render_sidebar()
    u = st.session_state.user
    tab = st.session_state.tab
    if tab == "scan":
        render_scan(u)
    elif tab == "records":
        render_records()
    elif tab == "patients":
        render_patients(u)
    elif tab == "stats" and u["role"] == "Doctor":
        render_stats()
