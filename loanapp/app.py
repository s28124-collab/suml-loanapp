import joblib
import numpy as np
import pandas as pd
import streamlit as st

MODEL_PATH = "models/best_lgbm_model.joblib"

st.set_page_config(
    page_title="Loan Default Prediction",
    page_icon="🏦",
    layout="centered",
)


@st.cache_resource
def load_model() -> dict:
    return joblib.load(MODEL_PATH)


def main() -> None:
    st.title("🏦 Loan Default Prediction System")
    st.markdown("Fill in the applicant details below to assess the default risk.")

    with st.form("loan_form"):
        col1, col2 = st.columns(2)

        with col1:
            age = st.number_input("Age", min_value=18, max_value=100, value=35, step=1)
            credit_score = st.number_input(
                "Credit Score", min_value=300, max_value=850, value=680, step=1
            )
            interest_rate = st.number_input(
                "Interest Rate (%)", min_value=0.1, max_value=35.0, value=10.5, step=0.1
            )
            annual_income = st.number_input(
                "Annual Income ($)", min_value=0, max_value=1000000, value=60000, step=1000
            )
            months_employed = st.number_input(
                "Months Employed", min_value=0, max_value=480, value=36, step=1
            )

        with col2:
            loan_term = st.selectbox(
                "Loan Term (months)", options=[12, 24, 36, 48, 60, 84, 120], index=2
            )
            loan_amount = st.number_input(
                "Loan Amount ($)", min_value=500, max_value=500000, value=15000, step=500
            )
            num_credit_lines = st.number_input(
                "Number of Credit Lines", min_value=0, max_value=50, value=3, step=1
            )
            dti_ratio = st.number_input(
                "Debt-to-Income Ratio",
                min_value=0.0,
                max_value=1.0,
                value=0.35,
                step=0.01,
                format="%.2f",
            )

        submitted = st.form_submit_button("Assess Default Risk", use_container_width=True)

    if submitted:
        try:
            artifact = load_model()
            model = artifact["model"]
            scaler = artifact["scaler"]
            features = artifact["features"]

            input_data = pd.DataFrame(
                [[age, credit_score, interest_rate, annual_income, months_employed,
                  loan_term, loan_amount, num_credit_lines, dti_ratio]],
                columns=features,
            )
            input_scaled = scaler.transform(input_data)
            probability = model.predict_proba(input_scaled)[0][1]
            prediction = model.predict(input_scaled)[0]

            st.divider()
            if prediction == 1:
                st.error(f"**High Default Risk** — Probability: {probability:.1%}")
            else:
                st.success(f"**Low Default Risk** — Probability: {probability:.1%}")

            st.progress(float(probability))
            st.caption(f"Default probability: {probability:.4f}")

        except FileNotFoundError:
            st.error(
                "Model file not found. Please run `python train_model.py` first to train the model."
            )


if __name__ == "__main__":
    main()
