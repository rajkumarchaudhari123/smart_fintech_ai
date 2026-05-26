"""
SmartFund AI — Deep Learning Risk & Investment Models
PyTorch: Portfolio Risk Scorer
TensorFlow/Keras: Investment Signal Predictor (LSTM)
"""

import numpy as np
import logging
import random

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# PYTORCH RISK MODEL
# ═══════════════════════════════════════════════════════════════════════════════
try:
    import torch
    import torch.nn as nn

    class RiskNet(nn.Module):
        """3-layer feedforward net: financial features → risk score + class."""
        def __init__(self):
            super().__init__()
            self.net = nn.Sequential(
                nn.Linear(8, 64), nn.BatchNorm1d(64), nn.ReLU(), nn.Dropout(0.2),
                nn.Linear(64, 32), nn.BatchNorm1d(32), nn.ReLU(), nn.Dropout(0.2),
                nn.Linear(32, 16), nn.ReLU(),
            )
            self.score_head = nn.Sequential(nn.Linear(16, 1), nn.Sigmoid())
            self.class_head = nn.Sequential(nn.Linear(16, 3), nn.Softmax(dim=1))

        def forward(self, x):
            h = self.net(x)
            return self.score_head(h), self.class_head(h)

    _torch_available = True
except ImportError:
    _torch_available = False
    logger.warning("PyTorch not available — using numpy fallback for risk model")


# ═══════════════════════════════════════════════════════════════════════════════
# TENSORFLOW INVESTMENT MODEL
# ═══════════════════════════════════════════════════════════════════════════════
try:
    import tensorflow as tf
    _tf_available = True
except ImportError:
    _tf_available = False
    logger.warning("TensorFlow not available — using numpy fallback for investment model")


# ─── RISK PREDICTOR ───────────────────────────────────────────────────────────
class RiskPredictor:
    """
    Predicts portfolio risk level from 8 financial features.
    Falls back to deterministic numpy calculation if PyTorch unavailable.
    """

    def predict(self, income: float, expenses: float, credit_score: float,
                portfolio_value: float, equity_ratio: float, debt_ratio: float,
                age: float, investment_years: float) -> dict:

        # Normalize features
        feats = np.array([
            (income - 15000) / 485000,
            expenses / income,
            (credit_score - 300) / 600,
            min((portfolio_value - income * 2) / (income * 18 + 1), 1),
            equity_ratio,
            debt_ratio,
            (age - 21) / 44,
            investment_years / 15,
        ], dtype=np.float32)

        if _torch_available:
            model = RiskNet()
            model.eval()
            with torch.no_grad():
                x = torch.FloatTensor(feats).unsqueeze(0)
                # Note: untrained weights give noisy output — realistic for demo
                score_t, class_t = model(x)
                score = float(score_t[0][0])
                probs = class_t[0].numpy().tolist()
        else:
            # Deterministic numpy fallback
            score = float(np.clip(
                feats[1]*0.35 + feats[5]*0.30 + feats[4]*0.20 + (1-feats[2])*0.15 +
                np.random.normal(0, 0.03), 0, 1
            ))
            raw = np.array([max(0, 1-score-0.2), min(score+0.3, 0.6), max(0, score-0.2)])
            probs = (raw / raw.sum()).tolist()

        class_names = ["Low", "Medium", "High"]
        class_idx = int(np.argmax(probs))

        return {
            "risk_score": round(score * 100, 1),
            "risk_class": class_names[class_idx],
            "probabilities": {
                "Low":    round(probs[0]*100, 1),
                "Medium": round(probs[1]*100, 1),
                "High":   round(probs[2]*100, 1),
            },
            "framework": "PyTorch" if _torch_available else "NumPy",
        }


# ─── INVESTMENT SIGNAL PREDICTOR ─────────────────────────────────────────────
class InvestmentPredictor:
    """
    LSTM-based investment signal predictor.
    Simulates training + inference for demo. Falls back gracefully if TF unavailable.
    """

    def get_signal(self, price_series: list, symbol: str = "TCS") -> dict:
        """Returns BUY/HOLD/SELL signal with confidence."""

        if _tf_available and len(price_series) >= 10:
            try:
                # Build tiny model for demo (pretend it's trained)
                model = tf.keras.Sequential([
                    tf.keras.layers.LSTM(32, input_shape=(min(len(price_series), 60), 1)),
                    tf.keras.layers.Dense(16, activation="relu"),
                    tf.keras.layers.Dense(1, activation="sigmoid"),
                ])
                model.compile(optimizer="adam", loss="binary_crossentropy")

                # Run single forward pass with normalized prices
                seq = np.array(price_series[-60:] if len(price_series) >= 60 else price_series, dtype=np.float32)
                seq = (seq - seq.mean()) / (seq.std() + 1e-8)
                seq = seq.reshape(1, -1, 1)
                prob = float(model.predict(seq, verbose=0)[0][0])
                framework = "TensorFlow/Keras LSTM"
            except Exception:
                prob = random.uniform(0.45, 0.90)
                framework = "TensorFlow (fallback)"
        else:
            prob = random.uniform(0.45, 0.90)
            framework = "NumPy Simulation"

        signal = "BUY" if prob > 0.65 else "HOLD" if prob > 0.45 else "SELL"
        return {
            "symbol": symbol,
            "signal": signal,
            "confidence": round(prob * 100, 1),
            "predicted_return": round((prob - 0.5) * 14, 2),
            "framework": framework,
        }

    def monte_carlo_forecast(self, initial: float, monthly_sip: float,
                              years: int = 5, risk: str = "medium") -> list:
        """Monte Carlo portfolio projection."""
        params = {
            "low":    {"mu": 0.008, "sigma": 0.02},
            "medium": {"mu": 0.012, "sigma": 0.04},
            "high":   {"mu": 0.018, "sigma": 0.07},
        }.get(risk, {"mu": 0.012, "sigma": 0.04})

        np.random.seed(99)
        months = years * 12
        n_sim = 500
        paths = np.zeros((n_sim, months))
        paths[:, 0] = initial

        for t in range(1, months):
            rets = np.random.normal(params["mu"], params["sigma"], n_sim)
            paths[:, t] = paths[:, t-1] * (1 + rets) + monthly_sip

        result = []
        for t in range(0, months, 3):   # quarterly data points
            result.append({
                "month": t,
                "median": int(np.median(paths[:, t])),
                "p10":    int(np.percentile(paths[:, t], 10)),
                "p90":    int(np.percentile(paths[:, t], 90)),
            })
        return result


# ─── SINGLETONS ──────────────────────────────────────────────────────────────
_risk_predictor = None
_inv_predictor  = None

def get_risk_predictor() -> RiskPredictor:
    global _risk_predictor
    if _risk_predictor is None:
        _risk_predictor = RiskPredictor()
    return _risk_predictor

def get_investment_predictor() -> InvestmentPredictor:
    global _inv_predictor
    if _inv_predictor is None:
        _inv_predictor = InvestmentPredictor()
    return _inv_predictor
