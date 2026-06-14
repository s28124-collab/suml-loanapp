import os

import joblib
import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

RANDOM_STATE = 42
MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "best_lgbm_model.joblib")

FEATURE_COLUMNS = [
    "Age",
    "CreditScore",
    "InterestRate",
    "AnnualIncome",
    "MonthsEmployed",
    "LoanTerm",
    "LoanAmount",
    "NumCreditLines",
    "DTIRatio",
]


def generate_loan_data(n_samples: int = 50000) -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_STATE)

    age = rng.integers(21, 75, n_samples).astype(float)
    credit_score = np.clip(rng.normal(680, 80, n_samples), 300, 850)
    annual_income = np.clip(rng.lognormal(10.8, 0.6, n_samples), 20000, 500000)
    months_employed = np.clip(rng.integers(0, 360, n_samples).astype(float), 0, 360)
    loan_amount = np.clip(rng.lognormal(10.2, 0.8, n_samples), 1000, 200000)
    loan_term = rng.choice([12, 24, 36, 48, 60, 84, 120], n_samples).astype(float)
    interest_rate = np.clip(rng.normal(10.5, 4.5, n_samples), 2.0, 30.0)
    num_credit_lines = np.clip(rng.integers(1, 20, n_samples).astype(float), 1, 20)
    dti_ratio = np.clip(rng.beta(2, 5, n_samples), 0.01, 0.99)

    credit_norm = (credit_score - 680) / 80
    dti_norm = (dti_ratio - 0.3) / 0.15
    interest_norm = (interest_rate - 10) / 5
    income_norm = (annual_income - 60000) / 30000
    loan_norm = (loan_amount - 15000) / 10000

    default_score = (
        -1.5 * credit_norm
        + 1.2 * dti_norm
        + 0.8 * interest_norm
        - 0.5 * income_norm
        + 0.3 * loan_norm
        + rng.normal(0, 1.0, n_samples)
        - 2.2
    )
    default_prob = 1 / (1 + np.exp(-default_score))
    default = (rng.uniform(0, 1, n_samples) < default_prob).astype(int)

    return pd.DataFrame(
        {
            "Age": age,
            "CreditScore": credit_score,
            "InterestRate": interest_rate,
            "AnnualIncome": annual_income,
            "MonthsEmployed": months_employed,
            "LoanTerm": loan_term,
            "LoanAmount": loan_amount,
            "NumCreditLines": num_credit_lines,
            "DTIRatio": dti_ratio,
            "Default": default,
        }
    )


def train_model() -> None:
    print("Generating loan dataset...")
    df = generate_loan_data(n_samples=50000)
    print(f"Dataset shape: {df.shape}")
    print(f"Default rate: {df['Default'].mean():.2%}")

    X = df[FEATURE_COLUMNS]
    y = df["Default"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )

    scaler = StandardScaler()
    X_train_scaled = pd.DataFrame(scaler.fit_transform(X_train), columns=FEATURE_COLUMNS)
    X_test_scaled = pd.DataFrame(scaler.transform(X_test), columns=FEATURE_COLUMNS)

    print("\nTraining LightGBM model...")
    model = LGBMClassifier(
        n_estimators=500,
        learning_rate=0.05,
        max_depth=6,
        num_leaves=31,
        min_child_samples=20,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_alpha=0.1,
        reg_lambda=0.1,
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    model.fit(
        X_train_scaled,
        y_train,
        eval_set=[(X_test_scaled, y_test)],
        callbacks=[],
    )

    y_pred = model.predict(X_test_scaled)
    y_prob = model.predict_proba(X_test_scaled)[:, 1]
    roc_auc = roc_auc_score(y_test, y_prob)

    print("\nModel evaluation on test set:")
    print(classification_report(y_test, y_pred))
    print(f"ROC-AUC: {roc_auc:.4f}")

    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump({"model": model, "scaler": scaler, "features": FEATURE_COLUMNS}, MODEL_PATH)
    print(f"\nModel saved to: {MODEL_PATH}")


if __name__ == "__main__":
    train_model()
