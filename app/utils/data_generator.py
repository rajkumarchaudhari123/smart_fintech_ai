"""
SmartFund AI — Dummy Data Generator
Generates realistic financial data for demo/interview purposes.
No database required — all data lives in memory.
"""

import random
import json
import math
from datetime import datetime, timedelta
from typing import Dict, List, Any


class DataGenerator:
    """Central source of all demo financial data."""

    def __init__(self):
        random.seed(42)
        self._user = self._build_user()
        self._transactions = self._build_transactions()
        self._stocks = self._build_stocks()
        self._portfolio = self._build_portfolio()
        self._admin_stats = self._build_admin_stats()

    # ─── USER PROFILE ────────────────────────────────────────────────────────
    def _build_user(self) -> Dict:
        return {
            "name": "Rahul Kumar",
            "email": "rahul@example.com",
            "age": 28,
            "employment": "Software Engineer @ TechCorp",
            "monthly_income": 85000,
            "monthly_expenses": 57500,
            "monthly_savings": 27500,
            "credit_score": 742,
            "existing_emi": 8500,
            "risk_tolerance": "medium",
            "investment_goal": "wealth_creation",
            "loan_eligibility_pct": 82,
            "investment_score": 74,
            "risk_level": "Medium",
            "emergency_fund": 45000,
            "emergency_fund_months": 1.6,
            "total_investments": 284500,
            "portfolio_returns_pct": 18.7,
        }

    # ─── TRANSACTIONS ────────────────────────────────────────────────────────
    def _build_transactions(self) -> List[Dict]:
        categories = ["Food & Dining", "Transport", "Shopping", "Utilities", "Entertainment", "Medical", "Education"]
        txns = []
        for i in range(90):
            date = datetime.now() - timedelta(days=i)
            txns.append({
                "id": f"TXN{1000+i}",
                "date": date.strftime("%Y-%m-%d"),
                "category": random.choice(categories),
                "amount": round(random.uniform(200, 8000), 2),
                "type": "debit" if random.random() > 0.15 else "credit",
                "description": random.choice(["Swiggy Order", "Uber Ride", "Amazon Purchase",
                                               "Electricity Bill", "Netflix", "Apollo Pharmacy",
                                               "Udemy Course", "Salary Credit", "Freelance Income"]),
            })
        return txns

    # ─── MONTHLY SUMMARY ─────────────────────────────────────────────────────
    def get_monthly_summary(self) -> List[Dict]:
        months = ["Dec", "Jan", "Feb", "Mar", "Apr", "May"]
        base_inc = 85000
        return [
            {
                "month": m,
                "income": base_inc + random.randint(-5000, 15000),
                "expenses": 57500 + random.randint(-8000, 10000),
                "savings": 27500 + random.randint(-5000, 12000),
            }
            for m in months
        ]

    # ─── STOCKS ──────────────────────────────────────────────────────────────
    def _build_stocks(self) -> List[Dict]:
        return [
            {"symbol": "TCS",      "name": "Tata Consultancy",    "price": 3842,  "change": +2.4,  "risk": "Low",    "confidence": 91, "tag": "BUY",  "sector": "IT"},
            {"symbol": "INFY",     "name": "Infosys Ltd",          "price": 1789,  "change": +1.8,  "risk": "Low",    "confidence": 87, "tag": "BUY",  "sector": "IT"},
            {"symbol": "HDFC",     "name": "HDFC Bank",            "price": 1654,  "change": +0.9,  "risk": "Low",    "confidence": 84, "tag": "HOLD", "sector": "Finance"},
            {"symbol": "RELIANCE", "name": "Reliance Industries",  "price": 2934,  "change": -0.4,  "risk": "Medium", "confidence": 76, "tag": "HOLD", "sector": "Energy"},
            {"symbol": "NVDA",     "name": "NVIDIA Corp",          "price": 138,   "change": +4.2,  "risk": "High",   "confidence": 88, "tag": "BUY",  "sector": "Tech"},
            {"symbol": "TSLA",     "name": "Tesla Inc",            "price": 248,   "change": -1.6,  "risk": "High",   "confidence": 62, "tag": "SAFE", "sector": "EV"},
        ]

    # ─── PORTFOLIO ───────────────────────────────────────────────────────────
    def _build_portfolio(self) -> Dict:
        return {
            "total_value": 284500,
            "invested": 240000,
            "returns": 44500,
            "returns_pct": 18.7,
            "allocation": [
                {"name": "Large Cap", "value": 35, "color": "#00D4FF", "amount": 99575},
                {"name": "Mid Cap",   "value": 22, "color": "#0066FF", "amount": 62590},
                {"name": "Bonds",     "value": 18, "color": "#00FF94", "amount": 51210},
                {"name": "Gold",      "value": 12, "color": "#FFB830", "amount": 34140},
                {"name": "Crypto",    "value": 8,  "color": "#FF4757", "amount": 22760},
                {"name": "Cash",      "value": 5,  "color": "#5A7A9A", "amount": 14225},
            ],
            "sip_plans": [
                {"name": "Nifty 50 Index Fund",  "monthly": 5000,  "duration": "5 years",  "expected_return": "12% p.a."},
                {"name": "TCS Direct Stock",      "monthly": 3000,  "duration": "3 years",  "expected_return": "15% p.a."},
                {"name": "Gold Sovereign Bond",   "monthly": 2000,  "duration": "8 years",  "expected_return": "8% p.a."},
                {"name": "HDFC Balanced Advantage","monthly": 5000, "duration": "7 years",  "expected_return": "13% p.a."},
            ],
        }

    # ─── ADMIN STATS ─────────────────────────────────────────────────────────
    def _build_admin_stats(self) -> Dict:
        return {
            "total_users": 12847,
            "active_users": 9341,
            "total_loan_apps": 4821,
            "approved_loans": 3240,
            "rejection_rate": 32.8,
            "ai_queries_today": 8423,
            "revenue_monthly": 2840000,
            "avg_credit_score": 718,
            "monthly_revenue": [
                {"month": "Jan", "revenue": 1800000, "users": 9200},
                {"month": "Feb", "revenue": 2100000, "users": 10100},
                {"month": "Mar", "revenue": 1950000, "users": 10800},
                {"month": "Apr", "revenue": 2400000, "users": 11500},
                {"month": "May", "revenue": 2840000, "users": 12847},
            ],
            "loan_status_dist": [
                {"status": "Approved", "count": 3240, "color": "#00FF94"},
                {"status": "Pending",  "count": 891,  "color": "#FFB830"},
                {"status": "Rejected", "count": 690,  "color": "#FF4757"},
            ],
        }

    # ─── INSIGHTS ────────────────────────────────────────────────────────────
    def get_insights(self) -> List[Dict]:
        u = self._user
        return [
            {"icon": "⚠️", "type": "warning", "title": "High Spending Alert",
             "text": f"Your monthly expenses (₹{u['monthly_expenses']:,}) are {round(u['monthly_expenses']/u['monthly_income']*100)}% of income. Target below 60%."},
            {"icon": "✅", "type": "success", "title": "Safe Investment Capacity",
             "text": f"You can safely invest ₹{int(u['monthly_savings']*0.3):,}/month based on current savings rate."},
            {"icon": "🔴", "type": "danger", "title": "Emergency Fund Low",
             "text": f"Emergency fund covers only {u['emergency_fund_months']} months. Build it to 6 months (₹{int(u['monthly_expenses']*6):,})."},
            {"icon": "📈", "type": "info", "title": "Loan Approval Outlook",
             "text": f"Your loan approval probability is {u['loan_eligibility_pct']}% based on CIBIL score {u['credit_score']}."},
            {"icon": "💡", "type": "success", "title": "Portfolio Diversification",
             "text": "Adding Nifty 50 index fund can reduce portfolio risk by 23% while maintaining returns."},
            {"icon": "🎯", "type": "info", "title": "SIP Recommendation",
             "text": "Starting ₹10,000/month SIP in index funds at age 28 can grow to ₹2.1Cr in 20 years (12% CAGR)."},
        ]

    # ─── GETTERS ─────────────────────────────────────────────────────────────
    def get_user(self): return self._user
    def get_stocks(self): return self._stocks
    def get_portfolio(self): return self._portfolio
    def get_admin_stats(self): return self._admin_stats
    def get_transactions(self, limit=20): return self._transactions[:limit]

    def get_stock_trend(self) -> List[Dict]:
        """30-day simulated price series for chart."""
        data = []
        tcs, nvda, hdfc = 3700, 120, 1620
        for i in range(30):
            tcs  += random.uniform(-40, 60)
            nvda += random.uniform(-3, 5)
            hdfc += random.uniform(-15, 20)
            data.append({"day": i+1, "TCS": round(tcs, 0), "NVDA": round(nvda, 2), "HDFC": round(hdfc, 0)})
        return data

    def get_savings_growth(self) -> List[Dict]:
        """12-month savings growth projection."""
        val = 45000
        data = []
        months = ["Jun","Jul","Aug","Sep","Oct","Nov","Dec","Jan","Feb","Mar","Apr","May"]
        for m in months:
            val += random.randint(15000, 35000)
            data.append({"month": m, "savings": round(val, 0)})
        return data
