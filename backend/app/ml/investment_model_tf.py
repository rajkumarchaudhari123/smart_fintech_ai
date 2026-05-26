"""
SmartFund AI — Investment Prediction Model (TensorFlow/Keras)
LSTM-based time series model for predicting investment returns
"""

import numpy as np
import logging
from typing import Tuple, List

logger = logging.getLogger(__name__)

# Lazy import TensorFlow to avoid startup overhead
_tf = None
def get_tf():
    global _tf
    if _tf is None:
        import tensorflow as tf
        _tf = tf
    return _tf


# ─── DATA GENERATOR ──────────────────────────────────────────────────────────
def generate_stock_timeseries(
    n_stocks: int = 10,
    n_timesteps: int = 500,
    seq_len: int = 60,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Generates synthetic stock price sequences with realistic patterns:
    - Trend component
    - Cyclical component
    - Random walk noise
    - Volatility clustering
    """
    np.random.seed(42)
    X, y = [], []

    for _ in range(n_stocks):
        base_price = np.random.uniform(100, 5000)
        trend = np.random.uniform(-0.0002, 0.0008)
        cycle_amp = np.random.uniform(0.01, 0.05)
        cycle_period = np.random.uniform(20, 60)
        volatility = np.random.uniform(0.01, 0.03)

        prices = [base_price]
        for t in range(1, n_timesteps):
            cycle = cycle_amp * np.sin(2 * np.pi * t / cycle_period)
            noise = np.random.normal(0, volatility * prices[-1])
            price = prices[-1] * (1 + trend + cycle / prices[-1]) + noise
            prices.append(max(price, 1))

        prices = np.array(prices)
        # Normalize per-sequence
        prices_norm = (prices - prices.mean()) / (prices.std() + 1e-8)

        for i in range(len(prices_norm) - seq_len - 1):
            X.append(prices_norm[i:i + seq_len])
            # Target: will price be higher 5 days later? (binary)
            future_ret = (prices[i + seq_len + 5] - prices[i + seq_len]) / prices[i + seq_len]
            y.append(1 if future_ret > 0.01 else 0)  # 1% return threshold

    return np.array(X)[..., np.newaxis], np.array(y)


# ─── MODEL BUILDER ───────────────────────────────────────────────────────────
def build_lstm_model(seq_len: int = 60, n_features: int = 1) -> "tf.keras.Model":
    """
    Bidirectional LSTM with attention for stock return prediction.
    Architecture: BiLSTM → LSTM → Dense → Sigmoid
    """
    tf = get_tf()

    inputs = tf.keras.Input(shape=(seq_len, n_features))

    # Bidirectional LSTM layer
    x = tf.keras.layers.Bidirectional(
        tf.keras.layers.LSTM(64, return_sequences=True, dropout=0.2, recurrent_dropout=0.1)
    )(inputs)

    # Attention mechanism
    attention = tf.keras.layers.Dense(1, activation="tanh")(x)
    attention = tf.keras.layers.Flatten()(attention)
    attention = tf.keras.layers.Activation("softmax")(attention)
    attention = tf.keras.layers.RepeatVector(128)(attention)
    attention = tf.keras.layers.Permute([2, 1])(attention)
    x = tf.keras.layers.Multiply()([x, attention])
    x = tf.keras.layers.Lambda(lambda z: tf.reduce_sum(z, axis=1))(x)

    # Second LSTM
    x = tf.keras.layers.Dense(32, activation="relu")(x)
    x = tf.keras.layers.BatchNormalization()(x)
    x = tf.keras.layers.Dropout(0.3)(x)

    # Output
    outputs = tf.keras.layers.Dense(1, activation="sigmoid")(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
        loss="binary_crossentropy",
        metrics=["accuracy", tf.keras.metrics.AUC(name="auc")],
    )

    return model


# ─── TRAINER ─────────────────────────────────────────────────────────────────
class InvestmentPredictor:
    def __init__(self):
        self.model = None
        self.seq_len = 60
        self.is_trained = False

    def train(self, epochs: int = 30, batch_size: int = 64):
        """Train LSTM model on synthetic stock data."""
        tf = get_tf()
        logger.info("Generating training data for LSTM model...")
        X, y = generate_stock_timeseries(n_stocks=50, n_timesteps=300, seq_len=self.seq_len)

        split = int(0.8 * len(X))
        X_train, X_val = X[:split], X[split:]
        y_train, y_val = y[:split], y[split:]

        logger.info(f"Training samples: {len(X_train)}, Val samples: {len(X_val)}")

        self.model = build_lstm_model(seq_len=self.seq_len)

        callbacks = [
            tf.keras.callbacks.EarlyStopping(patience=5, restore_best_weights=True),
            tf.keras.callbacks.ReduceLROnPlateau(factor=0.5, patience=3),
            tf.keras.callbacks.ModelCheckpoint(
                "saved_models/lstm_investment.h5",
                save_best_only=True,
                monitor="val_auc",
                mode="max",
            ),
        ]

        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=1,
        )

        self.is_trained = True
        logger.info("✅ LSTM Investment model training complete")
        return history.history

    def predict_investment_signal(self, price_sequence: List[float]) -> dict:
        """
        Given a 60-day price history, predict if investment will yield >1% return.
        """
        if not self.is_trained or self.model is None:
            # Return mock prediction for demo
            confidence = np.random.uniform(0.55, 0.92)
            return {
                "signal": "BUY" if confidence > 0.65 else "HOLD",
                "confidence": round(confidence * 100, 1),
                "predicted_return": round(np.random.uniform(-2, 8), 2),
                "model": "LSTM (demo mode)",
            }

        seq = np.array(price_sequence[-self.seq_len:])
        seq_norm = (seq - seq.mean()) / (seq.std() + 1e-8)
        X = seq_norm.reshape(1, self.seq_len, 1)

        prob = float(self.model.predict(X, verbose=0)[0][0])
        return {
            "signal": "BUY" if prob > 0.6 else "HOLD" if prob > 0.4 else "SELL",
            "confidence": round(prob * 100, 1),
            "predicted_return": round((prob - 0.5) * 12, 2),
            "model": "BiLSTM + Attention",
        }

    def simulate_portfolio_forecast(
        self,
        initial_value: float,
        monthly_sip: float,
        years: int,
        risk_level: str = "medium",
    ) -> List[dict]:
        """
        Monte Carlo simulation of portfolio growth over time.
        Returns: monthly portfolio values with confidence intervals.
        """
        risk_params = {
            "low":    {"mean_return": 0.008, "volatility": 0.02},
            "medium": {"mean_return": 0.012, "volatility": 0.04},
            "high":   {"mean_return": 0.018, "volatility": 0.07},
        }
        params = risk_params.get(risk_level, risk_params["medium"])
        mu = params["mean_return"]
        sigma = params["volatility"]

        months = years * 12
        n_simulations = 1000
        paths = np.zeros((n_simulations, months))
        paths[:, 0] = initial_value

        for t in range(1, months):
            returns = np.random.normal(mu, sigma, n_simulations)
            paths[:, t] = paths[:, t - 1] * (1 + returns) + monthly_sip

        # Extract percentiles
        forecast = []
        for t in range(months):
            forecast.append({
                "month": t,
                "median": round(float(np.median(paths[:, t])), 0),
                "p10": round(float(np.percentile(paths[:, t], 10)), 0),
                "p90": round(float(np.percentile(paths[:, t], 90)), 0),
            })

        return forecast
