"""
SmartFund AI — Risk Analysis Neural Network (PyTorch)
Deep learning model for portfolio risk scoring
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
import logging

logger = logging.getLogger(__name__)


# ─── NEURAL NETWORK ARCHITECTURE ─────────────────────────────────────────────
class RiskScoringNet(nn.Module):
    """
    3-layer feedforward neural network for financial risk scoring.
    Input: 8 financial features → Output: risk score (0-1) + risk class (3 classes)
    """

    def __init__(self, input_dim: int = 8, hidden_dims: list = [64, 32, 16]):
        super(RiskScoringNet, self).__init__()

        layers = []
        prev_dim = input_dim
        for h_dim in hidden_dims:
            layers.extend([
                nn.Linear(prev_dim, h_dim),
                nn.BatchNorm1d(h_dim),
                nn.ReLU(),
                nn.Dropout(0.2),
            ])
            prev_dim = h_dim

        self.feature_extractor = nn.Sequential(*layers)

        # Risk score output: continuous 0-1
        self.risk_score_head = nn.Sequential(
            nn.Linear(prev_dim, 1),
            nn.Sigmoid(),
        )

        # Risk class output: Low / Medium / High
        self.risk_class_head = nn.Sequential(
            nn.Linear(prev_dim, 3),
            nn.Softmax(dim=1),
        )

    def forward(self, x):
        features = self.feature_extractor(x)
        risk_score = self.risk_score_head(features)
        risk_class = self.risk_class_head(features)
        return risk_score, risk_class


# ─── DATASET ─────────────────────────────────────────────────────────────────
class FinancialRiskDataset(Dataset):
    """Synthetic financial risk dataset for training."""

    def __init__(self, n_samples: int = 5000):
        np.random.seed(42)

        # Generate correlated features
        income = np.random.normal(80000, 30000, n_samples).clip(15000, 500000)
        expenses_ratio = np.random.uniform(0.3, 0.9, n_samples)
        credit_score = np.random.normal(680, 80, n_samples).clip(300, 900)
        portfolio_value = income * np.random.uniform(2, 20, n_samples)
        equity_ratio = np.random.uniform(0, 1, n_samples)
        debt_ratio = np.random.uniform(0, 0.8, n_samples)
        age = np.random.uniform(21, 65, n_samples)
        investment_years = np.random.uniform(0, 15, n_samples)

        # Normalize features
        X = np.column_stack([
            (income - 15000) / 485000,
            expenses_ratio,
            (credit_score - 300) / 600,
            (portfolio_value - income * 2) / (income * 18),
            equity_ratio,
            debt_ratio,
            (age - 21) / 44,
            investment_years / 15,
        ])

        # Risk label: 0=Low, 1=Medium, 2=High
        risk_score = (
            expenses_ratio * 0.35
            + debt_ratio * 0.30
            + equity_ratio * 0.20
            + (1 - (credit_score - 300) / 600) * 0.15
        )
        labels = np.where(risk_score < 0.35, 0, np.where(risk_score < 0.60, 1, 2))

        self.X = torch.FloatTensor(X)
        self.y_score = torch.FloatTensor(risk_score.reshape(-1, 1))
        self.y_class = torch.LongTensor(labels)

    def __len__(self):
        return len(self.X)

    def __getitem__(self, idx):
        return self.X[idx], self.y_score[idx], self.y_class[idx]


# ─── TRAINER ─────────────────────────────────────────────────────────────────
class RiskModelTrainer:
    def __init__(self, device: str = "cpu"):
        self.device = torch.device(device)
        self.model = RiskScoringNet().to(self.device)
        self.optimizer = optim.Adam(self.model.parameters(), lr=0.001, weight_decay=1e-4)
        self.scheduler = optim.lr_scheduler.ReduceLROnPlateau(self.optimizer, patience=5)

    def train(self, epochs: int = 50, batch_size: int = 64):
        dataset = FinancialRiskDataset(5000)
        train_size = int(0.8 * len(dataset))
        val_size = len(dataset) - train_size
        train_set, val_set = torch.utils.data.random_split(dataset, [train_size, val_size])

        train_loader = DataLoader(train_set, batch_size=batch_size, shuffle=True)
        val_loader = DataLoader(val_set, batch_size=batch_size)

        criterion_score = nn.MSELoss()
        criterion_class = nn.CrossEntropyLoss()

        best_val_loss = float("inf")
        history = []

        for epoch in range(epochs):
            # Training
            self.model.train()
            train_loss = 0
            for X, y_score, y_class in train_loader:
                X, y_score, y_class = X.to(self.device), y_score.to(self.device), y_class.to(self.device)
                self.optimizer.zero_grad()
                pred_score, pred_class = self.model(X)
                loss = criterion_score(pred_score, y_score) + 0.5 * criterion_class(pred_class, y_class)
                loss.backward()
                nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
                self.optimizer.step()
                train_loss += loss.item()

            # Validation
            self.model.eval()
            val_loss = 0
            correct = 0
            with torch.no_grad():
                for X, y_score, y_class in val_loader:
                    X, y_score, y_class = X.to(self.device), y_score.to(self.device), y_class.to(self.device)
                    pred_score, pred_class = self.model(X)
                    val_loss += (criterion_score(pred_score, y_score) + 0.5 * criterion_class(pred_class, y_class)).item()
                    correct += (pred_class.argmax(1) == y_class).sum().item()

            avg_val_loss = val_loss / len(val_loader)
            accuracy = correct / val_size
            self.scheduler.step(avg_val_loss)

            if avg_val_loss < best_val_loss:
                best_val_loss = avg_val_loss
                torch.save(self.model.state_dict(), "saved_models/risk_model_best.pt")

            if epoch % 10 == 0:
                logger.info(f"Epoch {epoch:3d} | Train Loss: {train_loss/len(train_loader):.4f} | Val Loss: {avg_val_loss:.4f} | Acc: {accuracy:.3f}")
            history.append({"epoch": epoch, "train_loss": train_loss, "val_loss": avg_val_loss, "accuracy": accuracy})

        logger.info(f"✅ Training complete. Best val loss: {best_val_loss:.4f}")
        return history

    def predict(self, features: np.ndarray) -> dict:
        self.model.eval()
        with torch.no_grad():
            x = torch.FloatTensor(features).to(self.device)
            risk_score, risk_class_probs = self.model(x)

        score = float(risk_score[0][0])
        class_probs = risk_class_probs[0].numpy().tolist()
        risk_label = ["Low", "Medium", "High"][np.argmax(class_probs)]

        return {
            "risk_score": round(score * 100, 1),
            "risk_class": risk_label,
            "class_probabilities": {
                "Low": round(class_probs[0] * 100, 1),
                "Medium": round(class_probs[1] * 100, 1),
                "High": round(class_probs[2] * 100, 1),
            },
        }


# ─── INFERENCE HELPER ────────────────────────────────────────────────────────
def predict_portfolio_risk(
    income: float,
    expenses: float,
    credit_score: float,
    portfolio_value: float,
    equity_ratio: float,
    debt_ratio: float,
    age: float,
    investment_years: float,
) -> dict:
    """Convenience function for single-sample risk prediction."""
    features = np.array([[
        (income - 15000) / 485000,
        expenses / income,
        (credit_score - 300) / 600,
        min((portfolio_value - income * 2) / (income * 18), 1),
        equity_ratio,
        debt_ratio,
        (age - 21) / 44,
        investment_years / 15,
    ]])

    trainer = RiskModelTrainer()
    return trainer.predict(features)
