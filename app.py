"""
Loan Approval Prediction System
--------------------------------
A Streamlit web application that predicts whether a loan application
will be Approved or Rejected using a pre-trained RandomForestClassifier
(200 estimators, trained with LabelEncoder-encoded categorical features).

Run with:
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os

# =========================================================================
# PAGE CONFIGURATION (must be the first Streamlit command)
# =========================================================================
st.set_page_config(
    page_title="Loan Approval Prediction System",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================================
# SESSION STATE INITIALIZATION
# =========================================================================
# "page" controls which of the two pages is currently shown.
# "theme" controls Dark / Light mode.
if "page" not in st.session_state:
    st.session_state.page = "Home"

if "theme" not in st.session_state:
    st.session_state.theme = "Dark"


def go_to_prediction_page():
    """Callback used by the 'Start Prediction' button on the Home page."""
    st.session_state.page = "Loan Prediction"


# =========================================================================
# THEME / CSS STYLING
# =========================================================================
def load_css(theme: str):
    """
    Inject custom CSS depending on the selected theme.
    Dark mode  -> navy/black background, light text, blue accents.
    Light mode -> white/light-gray background, dark text, blue accents.
    """
    if theme == "Dark":
        bg_primary = "#0b1120"
        bg_secondary = "#111a2e"
        card_bg = "#152036"
        text_primary = "#f1f5f9"
        text_secondary = "#94a3b8"
        border_color = "#243452"
        accent = "#3b82f6"
        accent_dark = "#2563eb"
        success_bg = "#0f2e1c"
        success_border = "#22c55e"
        success_text = "#4ade80"
        error_bg = "#2e1414"
        error_border = "#ef4444"
        error_text = "#f87171"
    else:  # Light mode
        bg_primary = "#f8fafc"
        bg_secondary = "#ffffff"
        card_bg = "#ffffff"
        text_primary = "#0f172a"
        text_secondary = "#475569"
        border_color = "#e2e8f0"
        accent = "#2563eb"
        accent_dark = "#1d4ed8"
        success_bg = "#ecfdf3"
        success_border = "#22c55e"
        success_text = "#15803d"
        error_bg = "#fef2f2"
        error_border = "#ef4444"
        error_text = "#b91c1c"

    st.markdown(
        f"""
        <style>
        /* ---------- App background & base text ---------- */
        .stApp {{
            background-color: {bg_primary};
            color: {text_primary};
        }}
        section[data-testid="stSidebar"] {{
            background-color: {bg_secondary};
            border-right: 1px solid {border_color};
        }}
        h1, h2, h3, h4, h5, h6, p, span, label, .stMarkdown {{
            color: {text_primary};
        }}

        /* ---------- Header banner ---------- */
        .app-header {{
            background: linear-gradient(135deg, {accent_dark} 0%, {accent} 100%);
            padding: 2.5rem 2rem;
            border-radius: 16px;
            text-align: center;
            margin-bottom: 1.8rem;
        }}
        .app-header h1 {{
            color: #ffffff !important;
            font-size: 2.4rem;
            margin-bottom: 0.5rem;
            font-weight: 800;
        }}
        .app-header p {{
            color: #e2e8f0 !important;
            font-size: 1.05rem;
            max-width: 700px;
            margin: 0 auto;
        }}

        /* ---------- Generic card ---------- */
        .card {{
            background-color: {card_bg};
            border: 1px solid {border_color};
            border-radius: 14px;
            padding: 1.5rem 1.7rem;
            margin-bottom: 1.2rem;
        }}
        .card h3 {{
            margin-top: 0;
        }}
        .card p, .card li {{
            color: {text_secondary};
        }}

        /* ---------- Step boxes ---------- */
        .step-box {{
            background-color: {card_bg};
            border: 1px solid {border_color};
            border-left: 4px solid {accent};
            border-radius: 10px;
            padding: 1rem 1.2rem;
            margin-bottom: 0.8rem;
        }}

        /* ---------- Tech stack pill ---------- */
        .tech-pill {{
            display: inline-block;
            background-color: {bg_primary};
            border: 1px solid {accent};
            color: {accent};
            padding: 0.35rem 0.9rem;
            border-radius: 999px;
            margin: 0.25rem;
            font-size: 0.85rem;
            font-weight: 600;
        }}

        /* ---------- Disclaimer box ---------- */
        .disclaimer {{
            background-color: {bg_secondary};
            border: 1px dashed {border_color};
            border-radius: 10px;
            padding: 0.9rem 1.2rem;
            color: {text_secondary};
            font-size: 0.85rem;
            margin-top: 1.5rem;
        }}

        /* ---------- Result cards ---------- */
        .result-approved {{
            background-color: {success_bg};
            border: 1px solid {success_border};
            border-radius: 14px;
            padding: 1.8rem;
            text-align: center;
            margin-top: 1rem;
        }}
        .result-approved h2 {{
            color: {success_text} !important;
            margin-bottom: 0.3rem;
        }}
        .result-rejected {{
            background-color: {error_bg};
            border: 1px solid {error_border};
            border-radius: 14px;
            padding: 1.8rem;
            text-align: center;
            margin-top: 1rem;
        }}
        .result-rejected h2 {{
            color: {error_text} !important;
            margin-bottom: 0.3rem;
        }}

        /* ---------- Section heading with accent bar ---------- */
        .section-title {{
            border-left: 4px solid {accent};
            padding-left: 0.7rem;
            margin: 1.4rem 0 0.8rem 0;
        }}

        /* ---------- Buttons ---------- */
        .stButton > button {{
            background-color: {accent};
            color: #ffffff;
            border: none;
            border-radius: 10px;
            padding: 0.6rem 1.4rem;
            font-weight: 600;
            transition: background-color 0.15s ease-in-out;
        }}
        .stButton > button:hover {{
            background-color: {accent_dark};
            color: #ffffff;
        }}

        /* ---------- Inputs ---------- */
        div[data-baseweb="select"] > div, .stNumberInput input {{
            border-radius: 8px !important;
        }}

        footer {{visibility: hidden;}}

        /* ---------- Remove default Streamlit header white gap ---------- */
        header[data-testid="stHeader"] {{
            background-color: {bg_primary};
        }}
        div[data-testid="stToolbar"] {{
            background-color: {bg_primary};
        }}
        div[data-testid="stDecoration"] {{
            background-image: none;
            background-color: {bg_primary};
        }}
        div[data-testid="stAppViewContainer"] {{
            background-color: {bg_primary};
        }}
        div[data-testid="stMainBlockContainer"] {{
            padding-top: 1.5rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


load_css(st.session_state.theme)

# =========================================================================
# MODEL LOADING (cached, with graceful error handling)
# =========================================================================
MODEL_PATH = "loan_model.pkl"

# The exact feature order the model was trained on.
FEATURE_ORDER = [
    "no_of_dependents",
    "education",
    "self_employed",
    "income_annum",
    "loan_amount",
    "loan_term",
    "cibil_score",
    "residential_assets_value",
    "commercial_assets_value",
    "luxury_assets_value",
    "bank_asset_value",
]

# Encoding maps consistent with the LabelEncoder used during training.
EDUCATION_MAP = {"Graduate": 0, "Not Graduate": 1}
SELF_EMPLOYED_MAP = {"No": 0, "Yes": 1}

# The target was also LabelEncoded alphabetically: Approved -> 0, Rejected -> 1
LOAN_STATUS_MAP = {0: "Approved", 1: "Rejected"}


@st.cache_resource(show_spinner=False)
def load_model(path: str):
    """Load the trained model from disk. Returns None if it can't be loaded."""
    if not os.path.exists(path):
        return None
    try:
        return joblib.load(path)
    except Exception:
        return None


model = load_model(MODEL_PATH)

# =========================================================================
# SIDEBAR NAVIGATION
# =========================================================================
with st.sidebar:
    st.markdown("## 💰 Loan Approval System")
    st.markdown("---")

    if st.button("🏠 Home", use_container_width=True):
        st.session_state.page = "Home"

    if st.button("💰 Loan Prediction", use_container_width=True):
        st.session_state.page = "Loan Prediction"

    st.markdown("---")

    theme_icon = "🌙" if st.session_state.theme == "Dark" else "☀️"
    theme_label = f"{theme_icon} Switch to {'Light' if st.session_state.theme == 'Dark' else 'Dark'} Mode"
    if st.button(theme_label, use_container_width=True):
        st.session_state.theme = "Light" if st.session_state.theme == "Dark" else "Dark"
        st.rerun()

    st.markdown("---")
    if model is not None:
        st.success("✅ Model loaded")
    else:
        st.error("⚠️ Model not found")

    st.caption("Built with Streamlit · Scikit-learn · Random Forest")

# =========================================================================
# HOME PAGE
# =========================================================================
def render_home_page():
    st.markdown(
        """
        <div class="app-header">
            <h1>💰 Loan Approval Prediction System</h1>
            <p>An AI-powered system that predicts whether a loan application is
            likely to be Approved or Rejected using Machine Learning.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            """
            <div class="card">
                <h3>🤖 AI-Powered</h3>
                <p>Predictions are generated by a Random Forest model trained on
                historical loan application data.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div class="card">
                <h3>⚡ Instant Results</h3>
                <p>Get an approval or rejection prediction in seconds, along with
                a confidence score.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            """
            <div class="card">
                <h3>🔒 Secure & Local</h3>
                <p>All predictions run locally on your machine using a pre-trained
                model — no external data sharing.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # How it works
    st.markdown('<div class="section-title"><h3>⚙️ How It Works</h3></div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="step-box">1️⃣ &nbsp; <b>Enter applicant details</b> — fill in financial and personal information in the prediction form.</div>
        <div class="step-box">2️⃣ &nbsp; <b>Machine learning model analyzes the application</b> — a trained Random Forest model processes the inputs.</div>
        <div class="step-box">3️⃣ &nbsp; <b>System predicts loan approval status</b> — instantly see whether the loan is likely Approved or Rejected.</div>
        """,
        unsafe_allow_html=True,
    )

    # Technology stack
    st.markdown('<div class="section-title"><h3>🛠️ Technology Stack</h3></div>', unsafe_allow_html=True)
    tech_stack = ["Python", "Pandas", "NumPy", "Scikit-learn", "Random Forest", "Streamlit", "Joblib"]
    pills_html = "".join(f'<span class="tech-pill">{t}</span>' for t in tech_stack)
    st.markdown(f'<div class="card">{pills_html}</div>', unsafe_allow_html=True)

    # CTA button
    st.markdown("<br>", unsafe_allow_html=True)
    cta_col = st.columns([1, 1, 1])[1]
    with cta_col:
        st.button(
            "🚀 Start Prediction",
            use_container_width=True,
            on_click=go_to_prediction_page,
        )

    # Disclaimer
    st.markdown(
        """
        <div class="disclaimer">
            ⚠️ <b>Disclaimer:</b> This application is for educational and demonstration
            purposes only. Predictions generated here should not be treated as
            financial advice or an actual loan approval decision.
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================================
# PREDICTION PAGE
# =========================================================================
def render_prediction_page():
    st.markdown(
        """
        <div class="app-header">
            <h1>💰 Loan Prediction</h1>
            <p>Fill in the applicant's details below to get an instant loan approval prediction.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if model is None:
        st.error(
            f"❌ Could not find or load the model file **'{MODEL_PATH}'**. "
            "Please make sure `loan_model.pkl` is placed in the same folder as `app.py`."
        )
        return

    st.markdown('<div class="section-title"><h3>📝 Applicant Information</h3></div>', unsafe_allow_html=True)

    with st.form("loan_prediction_form"):
        col1, col2 = st.columns(2)

        with col1:
            no_of_dependents = st.number_input(
                "Number of Dependents", min_value=0, max_value=20, value=0, step=1
            )
            education = st.selectbox("Education", ["Graduate", "Not Graduate"])
            self_employed = st.selectbox("Self Employed", ["Yes", "No"])
            income_annum = st.number_input(
                "Annual Income (₹)", min_value=0, value=500000, step=10000
            )
            loan_amount = st.number_input(
                "Loan Amount (₹)", min_value=0, value=1000000, step=10000
            )
            loan_term = st.number_input(
                "Loan Term (in years)", min_value=1, max_value=40, value=10, step=1
            )

        with col2:
            cibil_score = st.number_input(
                "CIBIL Score", min_value=300, max_value=900, value=650, step=1
            )
            residential_assets_value = st.number_input(
                "Residential Assets Value (₹)", min_value=0, value=1000000, step=10000
            )
            commercial_assets_value = st.number_input(
                "Commercial Assets Value (₹)", min_value=0, value=500000, step=10000
            )
            luxury_assets_value = st.number_input(
                "Luxury Assets Value (₹)", min_value=0, value=500000, step=10000
            )
            bank_asset_value = st.number_input(
                "Bank Asset Value (₹)", min_value=0, value=500000, step=10000
            )

        st.markdown("<br>", unsafe_allow_html=True)
        submitted = st.form_submit_button("🔍 Predict Loan Approval", use_container_width=True)

    if submitted:
        run_prediction(
            no_of_dependents,
            education,
            self_employed,
            income_annum,
            loan_amount,
            loan_term,
            cibil_score,
            residential_assets_value,
            commercial_assets_value,
            luxury_assets_value,
            bank_asset_value,
        )


def run_prediction(
    no_of_dependents,
    education,
    self_employed,
    income_annum,
    loan_amount,
    loan_term,
    cibil_score,
    residential_assets_value,
    commercial_assets_value,
    luxury_assets_value,
    bank_asset_value,
):
    """Validate inputs, build the feature DataFrame, run the model, and display results."""

    # ---------------- Input validation ----------------
    errors = []
    if income_annum <= 0:
        errors.append("Annual Income must be greater than 0.")
    if loan_amount <= 0:
        errors.append("Loan Amount must be greater than 0.")
    if not (300 <= cibil_score <= 900):
        errors.append("CIBIL Score must be between 300 and 900.")
    if loan_term <= 0:
        errors.append("Loan Term must be greater than 0.")
    if no_of_dependents < 0:
        errors.append("Number of Dependents cannot be negative.")

    if errors:
        for e in errors:
            st.warning(f"⚠️ {e}")
        return

    try:
        # ---------------- Encode categorical fields ----------------
        education_encoded = EDUCATION_MAP[education]
        self_employed_encoded = SELF_EMPLOYED_MAP[self_employed]

        # ---------------- Build the input DataFrame ----------------
        input_dict = {
            "no_of_dependents": no_of_dependents,
            "education": education_encoded,
            "self_employed": self_employed_encoded,
            "income_annum": income_annum,
            "loan_amount": loan_amount,
            "loan_term": loan_term,
            "cibil_score": cibil_score,
            "residential_assets_value": residential_assets_value,
            "commercial_assets_value": commercial_assets_value,
            "luxury_assets_value": luxury_assets_value,
            "bank_asset_value": bank_asset_value,
        }

        # Ensure the exact column order the model expects.
        input_data = pd.DataFrame([input_dict])[FEATURE_ORDER]

        # Safety check: confirm all required features are present.
        missing_features = [f for f in FEATURE_ORDER if f not in input_data.columns]
        if missing_features:
            st.error(f"❌ Missing required model features: {', '.join(missing_features)}")
            return

        # ---------------- Run prediction ----------------
        prediction = model.predict(input_data)[0]

        confidence = None
        if hasattr(model, "predict_proba"):
            probabilities = model.predict_proba(input_data)[0]
            confidence = float(np.max(probabilities)) * 100

        predicted_label = LOAN_STATUS_MAP.get(int(prediction), str(prediction))

        display_result(predicted_label, confidence)

    except KeyError as e:
        st.error(f"❌ Invalid input value encountered: {e}")
    except Exception as e:
        st.error(f"❌ An error occurred while making the prediction: {e}")


def display_result(predicted_label: str, confidence):
    """Render the final prediction result in a styled card."""
    st.markdown('<div class="section-title"><h3>📊 Prediction Result</h3></div>', unsafe_allow_html=True)

    confidence_html = (
        f"<p style='font-size:1.1rem;'>Confidence: <b>{confidence:.2f}%</b></p>"
        if confidence is not None
        else ""
    )

    if predicted_label == "Approved":
        st.markdown(
            f"""
            <div class="result-approved">
                <h2>✅ Loan Approved</h2>
                <p>Based on the provided details, the applicant is likely to be approved for the loan.</p>
                {confidence_html}
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.balloons()
    else:
        st.markdown(
            f"""
            <div class="result-rejected">
                <h2>❌ Loan Rejected</h2>
                <p>Based on the provided details, the applicant is unlikely to be approved for the loan.</p>
                {confidence_html}
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="disclaimer">
            ⚠️ This prediction is generated by a machine learning model for
            educational/demo purposes only and does not constitute an actual
            financial or lending decision.
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================================
# PAGE ROUTER
# =========================================================================
if st.session_state.page == "Home":
    render_home_page()
elif st.session_state.page == "Loan Prediction":
    render_prediction_page()
