"""
SmartFund AI — Loan Eligibility ML Engine
Scikit-learn ensemble: Logistic Regression + Random Forest
Trains on synthetic CSV data, no external database needed.
"""

import numpy as np
import pandas as pd
import os
import pickle
import logging
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score

logger = logging.getLogger(__name__)
MODEL_PATH = os.path.join(os.path.dirname(__file__), "saved", "loan_ensemble.pkl")


# ─── SYNTHETIC DATASET ───────────────────────────────────────────────────────
def generate_dataset(n: int = 8000) -> pd.DataFrame:
    np.random.seed(42)
    salary       = np.random.normal(75000, 30000, n).clip(12000, 500000)
    expenses     = salary * np.random.uniform(0.35, 0.92, n)
    credit       = np.random.normal(680, 80, n).clip(300, 900).astype(int)
    existing_emi = salary * np.random.uniform(0, 0.28, n)
    age          = np.random.randint(21, 65, n)
    emp_type     = np.random.choice([1, 0.8, 0.6], n, p=[0.6, 0.25, 0.15])

    savings      = salary - expenses - existing_emi
    dti          = (expenses + existing_emi) / salary
    savings_rate = savings / salary

    score = (
        (credit - 300) / 600 * 40
        + (1 - dti) * 30
        + savings_rate * 20
        + (age - 21) / 44 * 5
        + emp_type * 5
    )
    approved = ((score + np.random.normal(0, 5, n)) > 45).astype(int)

    return pd.DataFrame({
        "salary": salary, "expenses": expenses, "credit_score": credit,
        "existing_emi": existing_emi, "age": age, "savings": savings,
        "dti": dti, "savings_rate": savings_rate, "emp_score": emp_type,
        "credit_norm": (credit - 300) / 600,
        "approved": approved,
    })


# ─── FEATURE VECTOR ──────────────────────────────────────────────────────────
def _features(d: dict) -> np.ndarray:
    salary  = float(d["salary"])
    exp     = float(d["expenses"])
    credit  = float(d["credit_score"])
    emi     = float(d.get("existing_emi", 0))
    age     = float(d["age"])
    savings = salary - exp - emi
    dti     = (exp + emi) / salary
    sr      = max(savings / salary, 0)
    emp     = {"salaried": 1.0, "self_employed": 0.8, "business": 0.6}.get(d.get("employment_type", "salaried"), 0.8)
    return np.array([[salary, exp, credit, emi, age, savings, dti, sr, emp, (credit-300)/600]])


# ─── MODEL ───────────────────────────────────────────────────────────────────
class LoanEligibilityModel:
    def __init__(self):
        self.lr = None
        self.rf = None
        self.gb = None
        self._load_or_train()

    def _load_or_train(self):
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        if os.path.exists(MODEL_PATH):
            try:
                with open(MODEL_PATH, "rb") as f:
                    bundle = pickle.load(f)
                    self.lr, self.rf, self.gb = bundle["lr"], bundle["rf"], bundle["gb"]
                logger.info("✅ Loan models loaded from disk")
            except Exception as e:
                logger.warning(f"⚠️ Failed to load models from disk: {e}. Retraining a fresh model...")
                self._train()
        else:
            self._train()

    def _train(self):
        df = generate_dataset(10000)
        feat_cols = ["salary","expenses","credit_score","existing_emi","age","savings","dti","savings_rate","emp_score","credit_norm"]
        X = df[feat_cols].values
        y = df["approved"].values
        X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

        self.lr = Pipeline([("sc", StandardScaler()), ("lr", LogisticRegression(max_iter=1000, class_weight="balanced"))])
        self.rf = Pipeline([("sc", StandardScaler()), ("rf", RandomForestClassifier(n_estimators=150, max_depth=7, class_weight="balanced", random_state=42))])
        self.gb = Pipeline([("sc", StandardScaler()), ("gb", GradientBoostingClassifier(n_estimators=80, learning_rate=0.1, max_depth=4, random_state=42))])

        self.lr.fit(X_tr, y_tr); self.rf.fit(X_tr, y_tr); self.gb.fit(X_tr, y_tr)

        lr_auc = roc_auc_score(y_te, self.lr.predict_proba(X_te)[:,1])
        rf_auc = roc_auc_score(y_te, self.rf.predict_proba(X_te)[:,1])
        logger.info(f"LR AUC={lr_auc:.3f} | RF AUC={rf_auc:.3f}")

        with open(MODEL_PATH, "wb") as f:
            pickle.dump({"lr": self.lr, "rf": self.rf, "gb": self.gb}, f)

    def predict(self, data: dict) -> dict:
        X = _features(data)
        lr_p = self.lr.predict_proba(X)[0][1]
        rf_p = self.rf.predict_proba(X)[0][1]
        gb_p = self.gb.predict_proba(X)[0][1]
        prob  = round((0.25*lr_p + 0.50*rf_p + 0.25*gb_p) * 100, 1)
        eligible = prob >= 50

        salary  = float(data["salary"])
        expenses= float(data["expenses"])
        credit  = int(data["credit_score"])
        emi     = float(data.get("existing_emi", 0))
        savings = salary - expenses - emi
        dti     = (expenses + emi) / salary

        mult = 60 if credit >= 750 else 48 if credit >= 700 else 36 if credit >= 650 else 24
        max_loan = round(savings * mult, -3)
        emi_cap  = max(0, salary * 0.35 - emi)
        sug_emi  = round(min(emi_cap, max_loan / 48), -2)
        rate     = 8.5 if credit >= 750 else 10.5 if credit >= 700 else 13.5
        risk     = "Low" if dti < 0.35 else "Medium" if dti < 0.55 else "High"

        reasons = []
        if credit >= 750:   reasons.append("Excellent CIBIL score")
        elif credit >= 700: reasons.append("Good CIBIL score")
        else:               reasons.append("Below-average CIBIL score")
        if dti < 0.35:      reasons.append("healthy DTI ratio")
        elif dti < 0.55:    reasons.append("moderate debt burden")
        else:               reasons.append("high existing debt")
        if savings > 20000: reasons.append("strong savings")
        else:               reasons.append("limited savings buffer")

        return {
            "eligible": eligible,
            "probability": prob,
            "risk_level": risk,
            "max_loan": max(0, max_loan),
            "suggested_emi": max(0, sug_emi),
            "tenure_months": 48,
            "interest_rate": rate,
            "dti": round(dti * 100, 1),
            "reason": f"{', '.join(reasons).capitalize()}.",
            "model_scores": {"LR": round(lr_p*100,1), "RF": round(rf_p*100,1), "GB": round(gb_p*100,1)},
        }


# Singleton
_model = None
def get_loan_model() -> LoanEligibilityModel:
    global _model
    if _model is None:
        _model = LoanEligibilityModel()
    return _model
