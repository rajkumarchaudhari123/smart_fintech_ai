"""
SmartFund AI — Loan Eligibility ML Model
Ensemble: Logistic Regression + Random Forest + feature engineering
"""

import numpy as np
import pandas as pd
import joblib
import os
import logging
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.pipeline import Pipeline

logger = logging.getLogger(__name__)

MODEL_DIR = Path(__file__).parent / "saved_models"
MODEL_DIR.mkdir(exist_ok=True)


# ─── SYNTHETIC DATASET GENERATOR ─────────────────────────────────────────────
def generate_loan_dataset(n_samples: int = 5000) -> pd.DataFrame:
    """
    Generates a realistic synthetic loan dataset with plausible correlations.
    Higher credit scores + lower DTI = higher approval probability.
    """
    np.random.seed(42)

    salary = np.random.normal(75000, 30000, n_samples).clip(15000, 500000)
    expenses = salary * np.random.uniform(0.4, 0.9, n_samples)
    credit_score = np.random.normal(680, 80, n_samples).clip(300, 900).astype(int)
    existing_loans = salary * np.random.uniform(0, 0.3, n_samples)
    age = np.random.randint(21, 65, n_samples)
    employment_type = np.random.choice(["salaried", "self_employed", "business"], n_samples,
                                        p=[0.6, 0.25, 0.15])

    # Feature engineering
    savings = salary - expenses - existing_loans
    dti = (expenses + existing_loans) / salary  # Debt-to-income ratio
    savings_rate = savings / salary

    # Realistic approval logic (mirrors actual credit scoring)
    score = (
        (credit_score - 300) / 600 * 40       # Credit score: 40% weight
        + (1 - dti) * 30                        # DTI: 30% weight
        + savings_rate * 20                     # Savings rate: 20% weight
        + (age - 21) / 44 * 5                   # Age: 5% weight
        + (employment_type == "salaried") * 5   # Employment: 5% weight
    )

    # Add noise and threshold
    noise = np.random.normal(0, 5, n_samples)
    approved = ((score + noise) > 45).astype(int)

    return pd.DataFrame({
        "salary": salary,
        "expenses": expenses,
        "credit_score": credit_score,
        "existing_loans": existing_loans,
        "age": age,
        "employment_type": employment_type,
        "savings": savings,
        "dti": dti,
        "savings_rate": savings_rate,
        "approved": approved,
    })


# ─── FEATURE ENGINEERING ─────────────────────────────────────────────────────
def engineer_features(data: dict) -> np.ndarray:
    """Transform raw input into ML feature vector."""
    salary = data["salary"]
    expenses = data["expenses"]
    existing_loans = data.get("existing_loans", 0)
    credit_score = data["credit_score"]
    age = data["age"]

    savings = salary - expenses - existing_loans
    dti = (expenses + existing_loans) / salary
    savings_rate = max(savings / salary, 0)
    credit_normalized = (credit_score - 300) / 600
    emp_map = {"salaried": 1, "self_employed": 0.7, "business": 0.8}
    emp_score = emp_map.get(data.get("employment_type", "salaried"), 0.8)

    return np.array([[
        salary,
        expenses,
        credit_score,
        existing_loans,
        age,
        savings,
        dti,
        savings_rate,
        credit_normalized,
        emp_score,
    ]])


# ─── MODEL CLASS ─────────────────────────────────────────────────────────────
class LoanPredictor:
    def __init__(self):
        self.lr_pipeline = None
        self.rf_pipeline = None
        self.gb_pipeline = None
        self.is_trained = False

    def train(self, df: pd.DataFrame = None):
        """Train all three models on synthetic data."""
        if df is None:
            logger.info("Generating synthetic training dataset...")
            df = generate_loan_dataset(10000)

        emp_enc = LabelEncoder()
        df["emp_encoded"] = emp_enc.fit_transform(df["employment_type"])

        feature_cols = ["salary", "expenses", "credit_score", "existing_loans",
                        "age", "savings", "dti", "savings_rate",
                        "(credit_score - 300) / 600", "emp_encoded"]

        # Manual feature matrix
        X = np.column_stack([
            df["salary"], df["expenses"], df["credit_score"],
            df["existing_loans"], df["age"], df["savings"],
            df["dti"], df["savings_rate"],
            (df["credit_score"] - 300) / 600,
            df["emp_encoded"],
        ])
        y = df["approved"].values

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        # Logistic Regression Pipeline
        self.lr_pipeline = Pipeline([
            ("scaler", StandardScaler()),
            ("lr", LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced")),
        ])
        self.lr_pipeline.fit(X_train, y_train)

        # Random Forest Pipeline
        self.rf_pipeline = Pipeline([
            ("scaler", StandardScaler()),
            ("rf", RandomForestClassifier(n_estimators=200, max_depth=8,
                                          min_samples_split=5, class_weight="balanced",
                                          random_state=42, n_jobs=-1)),
        ])
        self.rf_pipeline.fit(X_train, y_train)

        # Gradient Boosting (tertiary model)
        self.gb_pipeline = Pipeline([
            ("scaler", StandardScaler()),
            ("gb", GradientBoostingClassifier(n_estimators=100, learning_rate=0.1,
                                               max_depth=4, random_state=42)),
        ])
        self.gb_pipeline.fit(X_train, y_train)

        # Evaluation
        lr_auc = roc_auc_score(y_test, self.lr_pipeline.predict_proba(X_test)[:, 1])
        rf_auc = roc_auc_score(y_test, self.rf_pipeline.predict_proba(X_test)[:, 1])
        logger.info(f"Model AUCs → LR: {lr_auc:.3f} | RF: {rf_auc:.3f}")

        self.is_trained = True
        self._save_models()
        return {"lr_auc": lr_auc, "rf_auc": rf_auc}

    def _save_models(self):
        joblib.dump(self.lr_pipeline, MODEL_DIR / "lr_pipeline.pkl")
        joblib.dump(self.rf_pipeline, MODEL_DIR / "rf_pipeline.pkl")
        joblib.dump(self.gb_pipeline, MODEL_DIR / "gb_pipeline.pkl")
        logger.info("✅ Models saved to disk")

    def load_or_train(self):
        """Load from disk if available, else train fresh."""
        try:
            self.lr_pipeline = joblib.load(MODEL_DIR / "lr_pipeline.pkl")
            self.rf_pipeline = joblib.load(MODEL_DIR / "rf_pipeline.pkl")
            self.gb_pipeline = joblib.load(MODEL_DIR / "gb_pipeline.pkl")
            self.is_trained = True
            logger.info("✅ Pre-trained models loaded from disk")
        except FileNotFoundError:
            logger.info("No saved models found — training from scratch...")
            self.train()

    def predict(self, data: dict) -> dict:
        """Run ensemble prediction and return structured result."""
        if not self.is_trained:
            self.load_or_train()

        features = engineer_features(data)

        # Ensemble: weighted average (RF gets higher weight)
        lr_prob = self.lr_pipeline.predict_proba(features)[0][1]
        rf_prob = self.rf_pipeline.predict_proba(features)[0][1]
        gb_prob = self.gb_pipeline.predict_proba(features)[0][1]
        ensemble_prob = 0.25 * lr_prob + 0.50 * rf_prob + 0.25 * gb_prob

        probability = round(ensemble_prob * 100, 1)
        eligible = probability >= 50

        # Business logic
        salary = data["salary"]
        expenses = data["expenses"]
        existing_loans = data.get("existing_loans", 0)
        credit_score = data["credit_score"]
        savings = salary - expenses - existing_loans
        dti = (expenses + existing_loans) / salary

        # Max loan: 60x monthly savings, capped by credit score tier
        credit_multiplier = {range(750, 901): 60, range(700, 750): 48,
                             range(650, 700): 36, range(300, 650): 24}
        loan_mult = next((v for k, v in credit_multiplier.items() if credit_score in k), 24)
        max_loan = round(savings * loan_mult, -3)

        # EMI calculation: reduce to 35% of take-home
        emi_capacity = max(0, salary * 0.35 - existing_loans)
        suggested_emi = round(min(emi_capacity, max_loan / 48), -2)
        tenure = 48 if credit_score >= 700 else 36

        # Interest rate (lower for better credit)
        interest_rate = 8.5 if credit_score >= 750 else 10.5 if credit_score >= 700 else 13.5

        risk_level = "Low" if dti < 0.35 else "Medium" if dti < 0.55 else "High"

        reason = self._generate_reason(eligible, credit_score, dti, savings)
        confidence = round((0.25 * abs(lr_prob - 0.5) + 0.5 * abs(rf_prob - 0.5)) * 2, 2)

        return {
            "eligible": eligible,
            "probability": probability,
            "risk_level": risk_level,
            "max_loan_amount": max(0, max_loan),
            "suggested_emi": max(0, suggested_emi),
            "tenure_months": tenure,
            "interest_rate": interest_rate,
            "reason": reason,
            "model_confidence": confidence,
            "debt_to_income_ratio": round(dti * 100, 1),
        }

    def _generate_reason(self, eligible, credit_score, dti, savings):
        reasons = []
        if credit_score >= 750:
            reasons.append("Excellent credit score")
        elif credit_score >= 700:
            reasons.append("Good credit score")
        else:
            reasons.append("Credit score needs improvement")

        if dti < 0.35:
            reasons.append("healthy debt-to-income ratio")
        elif dti < 0.55:
            reasons.append("moderate debt burden")
        else:
            reasons.append("high existing debt load")

        if savings > 20000:
            reasons.append("strong monthly savings")
        elif savings > 10000:
            reasons.append("adequate savings buffer")
        else:
            reasons.append("low savings margin")

        verdict = "Application looks strong." if eligible else "Consider reducing existing EMIs."
        return f"{', '.join(reasons).capitalize()}. {verdict}"
