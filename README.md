# 🚀 SmartFund AI — Python Fintech Platform

> Production-grade AI financial platform · FastAPI · Scikit-learn · PyTorch · TensorFlow · Jinja2 · Chart.js

**No database. No Node.js. No React. Pure Python.**

---

## ✨ Features

| Page | What It Does |
|------|-------------|
| `/` | Landing page — hero, features, stats, testimonials |
| `/dashboard` | Full financial dashboard — 8 KPI cards, area chart, portfolio pie, transactions |
| `/loan` | AI loan eligibility — sklearn ensemble with sliders + visual result |
| `/stocks` | Stock recommendations — 6 cards + 30-day trend chart |
| `/insights` | AI financial insights — spending breakdown + action plan |
| `/portfolio` | Portfolio analytics — allocation pie + savings growth + SIP plans |
| `/chatbot` | AI chat assistant — 12+ intelligent canned responses |
| `/admin` | Admin panel — revenue chart, loan distribution, ML model stats |

---

## 🤖 ML Models Included

- **Scikit-learn Ensemble** (LR + RF + GBM) — Loan eligibility, auto-trains on first run
- **PyTorch Neural Net** — Portfolio risk scorer (3-layer + BatchNorm)  
- **TensorFlow BiLSTM** — Investment signal predictor (falls back to numpy if TF not installed)

---

## 🚀 Quick Start

```bash
# 1. Clone / download the project
cd smartfund_py

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# Optional: for PyTorch and TensorFlow demos
pip install torch tensorflow

# 4. Run the server
python -m uvicorn app.main:app --reload --port 8000

# 5. Open browser
# http://localhost:8000
```

The ML loan model **auto-trains on first run** (takes ~10 seconds, saved to disk after).

---

## 📁 Project Structure

```
smartfund_py/
├── app/
│   ├── main.py                    # FastAPI app entry point
│   ├── routes/
│   │   ├── home.py                # GET /
│   │   ├── dashboard.py           # GET /dashboard
│   │   ├── loan.py                # GET+POST /loan
│   │   ├── stocks.py              # GET /stocks
│   │   ├── insights.py            # GET /insights
│   │   ├── portfolio.py           # GET /portfolio
│   │   ├── chatbot.py             # GET /chatbot + POST /api/chat
│   │   └── admin.py               # GET /admin
│   ├── ml_models/
│   │   ├── loan_model.py          # Scikit-learn ensemble (auto-trains)
│   │   ├── deep_models.py         # PyTorch + TensorFlow models
│   │   └── saved/                 # Pickled model weights (auto-created)
│   └── utils/
│       └── data_generator.py      # All dummy financial data
├── templates/
│   ├── base.html                  # Nav + footer inherited by all pages
│   ├── home.html
│   ├── dashboard.html
│   ├── loan.html
│   ├── stocks.html
│   ├── insights.html
│   ├── portfolio.html
│   ├── chatbot.html
│   └── admin.html
├── static/
│   ├── css/main.css               # Full premium dark theme CSS
│   └── js/main.js                 # Shared JS (counters, fade-in, Chart.js defaults)
├── requirements.txt
└── README.md
```

---

## 🎨 Design System

- **Fonts**: Syne (headings) + DM Sans (body) via Google Fonts
- **Colors**: Deep navy bg · cyan primary · green accent · red danger
- **Cards**: Glassmorphism with backdrop-filter blur
- **Charts**: Chart.js 4.4 (Area, Bar, Doughnut, Line)
- **Animations**: CSS fade-in on scroll · animated counters · progress bars

---

## 📡 API Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/` | Home page |
| GET | `/dashboard` | Dashboard |
| GET | `/loan` | Loan form |
| POST | `/loan` | Run ML prediction |
| GET | `/stocks` | Stock recommendations |
| GET | `/insights` | AI insights |
| GET | `/portfolio` | Portfolio analytics |
| GET | `/chatbot` | Chat UI |
| POST | `/api/chat` | Chat API (JSON) |
| GET | `/admin` | Admin panel |
| GET | `/api/docs` | FastAPI Swagger docs |

### Chat API Example
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Can I invest in stocks?"}'

# Response:
# {"reply": "Based on your ₹27,500/month savings and medium risk profile..."}
```

### Loan Prediction Example
```bash
curl -X POST http://localhost:8000/loan \
  -F "salary=85000" -F "expenses=57500" \
  -F "credit_score=742" -F "existing_emi=8500" \
  -F "age=28" -F "employment_type=salaried"
```

---

## 🧪 Tech Stack

| Layer | Technology |
|-------|-----------|
| Web Framework | FastAPI 0.111 |
| Templating | Jinja2 3.1 |
| ML — Classification | Scikit-learn (LR + RF + GBM) |
| ML — Neural Net | PyTorch (optional) |
| ML — Time Series | TensorFlow/Keras (optional) |
| Data | NumPy + Pandas |
| Charts | Chart.js 4.4 (CDN) |
| Fonts | Google Fonts (CDN) |
| No Database | Pure in-memory Python dicts |

---

## 💼 Interview Talking Points

1. **"How does the loan model work?"** — Scikit-learn ensemble: Logistic Regression (25%) + Random Forest (50%) + Gradient Boosting (25%). Trained on 10,000 synthetic records, AUC ~0.91. Auto-retrains if no saved model found.

2. **"Why no database?"** — Intentional: demonstrates clean separation of ML logic, data generation, and presentation. In production, swap `DataGenerator` for SQLAlchemy models.

3. **"How is the PyTorch model used?"** — Risk scoring with 3-layer net + BatchNorm. Falls back gracefully to numpy if PyTorch not installed — good production practice.

4. **"What's the architecture pattern?"** — Routes → Services → ML Models. Clean separation. Each route is <30 lines. Jinja2 templates inherit from base.html.

---

Built by **Rahul Kumar** · [rkcreations.online](https://rkcreations.online)
