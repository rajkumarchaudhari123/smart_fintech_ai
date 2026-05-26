-- ============================================================
-- SmartFund AI — PostgreSQL Database Schema
-- Production-grade schema with proper indexes and constraints
-- ============================================================

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";  -- For fuzzy text search

-- ─── ENUMS ──────────────────────────────────────────────────────────────────
CREATE TYPE employment_type AS ENUM ('salaried', 'self_employed', 'business', 'freelance');
CREATE TYPE risk_level AS ENUM ('low', 'medium', 'high');
CREATE TYPE loan_status AS ENUM ('pending', 'approved', 'rejected', 'disbursed', 'closed');
CREATE TYPE transaction_type AS ENUM ('income', 'expense', 'investment', 'loan_emi', 'transfer');
CREATE TYPE subscription_plan AS ENUM ('free', 'pro', 'enterprise');

-- ─── USERS ──────────────────────────────────────────────────────────────────
CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    firebase_uid    VARCHAR(128) UNIQUE NOT NULL,
    email           VARCHAR(255) UNIQUE NOT NULL,
    full_name       VARCHAR(255) NOT NULL,
    phone           VARCHAR(15),
    date_of_birth   DATE,
    pan_number      VARCHAR(10),                      -- Masked in API responses
    employment_type employment_type DEFAULT 'salaried',
    subscription    subscription_plan DEFAULT 'free',
    is_admin        BOOLEAN DEFAULT FALSE,
    is_active       BOOLEAN DEFAULT TRUE,
    onboarding_done BOOLEAN DEFAULT FALSE,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_firebase ON users(firebase_uid);

-- ─── FINANCIAL PROFILES ──────────────────────────────────────────────────────
CREATE TABLE financial_profiles (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id             UUID REFERENCES users(id) ON DELETE CASCADE,
    monthly_income      DECIMAL(12, 2) NOT NULL,
    monthly_expenses    DECIMAL(12, 2),
    monthly_savings     DECIMAL(12, 2) GENERATED ALWAYS AS (monthly_income - COALESCE(monthly_expenses, 0)) STORED,
    credit_score        SMALLINT CHECK (credit_score BETWEEN 300 AND 900),
    existing_loans_emi  DECIMAL(10, 2) DEFAULT 0,
    total_assets        DECIMAL(14, 2),
    total_liabilities   DECIMAL(14, 2),
    net_worth           DECIMAL(14, 2) GENERATED ALWAYS AS (COALESCE(total_assets, 0) - COALESCE(total_liabilities, 0)) STORED,
    risk_tolerance      risk_level DEFAULT 'medium',
    investment_goal     VARCHAR(100),
    profile_updated_at  TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id)
);

-- ─── TRANSACTIONS ────────────────────────────────────────────────────────────
CREATE TABLE transactions (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID REFERENCES users(id) ON DELETE CASCADE,
    type            transaction_type NOT NULL,
    amount          DECIMAL(12, 2) NOT NULL,
    currency        CHAR(3) DEFAULT 'INR',
    category        VARCHAR(50),                      -- food, transport, salary, etc.
    description     TEXT,
    merchant        VARCHAR(255),
    transaction_date DATE NOT NULL DEFAULT CURRENT_DATE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_transactions_user_date ON transactions(user_id, transaction_date DESC);
CREATE INDEX idx_transactions_type ON transactions(type);
CREATE INDEX idx_transactions_category ON transactions(category);

-- ─── LOAN APPLICATIONS ───────────────────────────────────────────────────────
CREATE TABLE loan_applications (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id             UUID REFERENCES users(id) ON DELETE CASCADE,
    loan_type           VARCHAR(50) DEFAULT 'personal',  -- personal, home, vehicle, education
    requested_amount    DECIMAL(12, 2) NOT NULL,
    approved_amount     DECIMAL(12, 2),
    interest_rate       DECIMAL(5, 2),
    tenure_months       SMALLINT,
    emi_amount          DECIMAL(10, 2),
    status              loan_status DEFAULT 'pending',

    -- ML Prediction snapshot
    ml_probability      DECIMAL(5, 2),                -- Approval probability from model
    ml_risk_level       risk_level,
    ml_model_version    VARCHAR(20),

    -- Input features (stored for audit/retraining)
    input_salary        DECIMAL(12, 2),
    input_credit_score  SMALLINT,
    input_dti           DECIMAL(5, 4),

    applied_at          TIMESTAMPTZ DEFAULT NOW(),
    decided_at          TIMESTAMPTZ,
    disbursed_at        TIMESTAMPTZ
);

CREATE INDEX idx_loans_user ON loan_applications(user_id);
CREATE INDEX idx_loans_status ON loan_applications(status);
CREATE INDEX idx_loans_applied_at ON loan_applications(applied_at DESC);

-- ─── PORTFOLIOS ──────────────────────────────────────────────────────────────
CREATE TABLE portfolios (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID REFERENCES users(id) ON DELETE CASCADE,
    name            VARCHAR(100) DEFAULT 'My Portfolio',
    total_value     DECIMAL(14, 2),
    invested_amount DECIMAL(14, 2),
    returns_pct     DECIMAL(6, 2),
    risk_score      DECIMAL(5, 2),
    last_valued_at  TIMESTAMPTZ DEFAULT NOW(),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE portfolio_holdings (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    portfolio_id    UUID REFERENCES portfolios(id) ON DELETE CASCADE,
    symbol          VARCHAR(20) NOT NULL,
    asset_type      VARCHAR(20) DEFAULT 'equity',  -- equity, bond, gold, mutual_fund, crypto
    quantity        DECIMAL(12, 4),
    avg_buy_price   DECIMAL(12, 2),
    current_price   DECIMAL(12, 2),
    allocation_pct  DECIMAL(5, 2),
    unrealized_pnl  DECIMAL(12, 2),
    last_updated    TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_holdings_portfolio ON portfolio_holdings(portfolio_id);
CREATE INDEX idx_holdings_symbol ON portfolio_holdings(symbol);

-- ─── AI PREDICTION LOGS ──────────────────────────────────────────────────────
CREATE TABLE ai_prediction_logs (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID REFERENCES users(id) ON DELETE SET NULL,
    prediction_type VARCHAR(50) NOT NULL,           -- loan, risk, stock, insight
    model_name      VARCHAR(100),
    input_payload   JSONB,
    output_payload  JSONB,
    latency_ms      INTEGER,
    model_version   VARCHAR(20),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_ai_logs_user ON ai_prediction_logs(user_id);
CREATE INDEX idx_ai_logs_type ON ai_prediction_logs(prediction_type);
CREATE INDEX idx_ai_logs_created ON ai_prediction_logs(created_at DESC);

-- ─── NOTIFICATIONS ───────────────────────────────────────────────────────────
CREATE TABLE notifications (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id     UUID REFERENCES users(id) ON DELETE CASCADE,
    type        VARCHAR(50),  -- alert, insight, loan_update, market_news
    title       VARCHAR(255) NOT NULL,
    body        TEXT,
    is_read     BOOLEAN DEFAULT FALSE,
    data        JSONB,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_notifications_user_unread ON notifications(user_id, is_read) WHERE is_read = FALSE;

-- ─── STOCK WATCHLIST ─────────────────────────────────────────────────────────
CREATE TABLE watchlist (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id     UUID REFERENCES users(id) ON DELETE CASCADE,
    symbol      VARCHAR(20) NOT NULL,
    added_at    TIMESTAMPTZ DEFAULT NOW(),
    alert_price DECIMAL(10, 2),  -- Price alert threshold
    UNIQUE(user_id, symbol)
);

-- ─── ADMIN / PLATFORM METRICS ────────────────────────────────────────────────
CREATE TABLE platform_metrics (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    metric_date     DATE NOT NULL,
    total_users     INTEGER,
    active_users    INTEGER,
    new_signups     INTEGER,
    loan_apps       INTEGER,
    approved_loans  INTEGER,
    ai_queries      INTEGER,
    revenue_inr     DECIMAL(14, 2),
    UNIQUE(metric_date)
);

-- ─── VIEWS ───────────────────────────────────────────────────────────────────
-- User dashboard summary view
CREATE VIEW user_dashboard_summary AS
SELECT
    u.id AS user_id,
    u.full_name,
    u.subscription,
    fp.monthly_income,
    fp.monthly_expenses,
    fp.monthly_savings,
    fp.credit_score,
    fp.risk_tolerance,
    fp.net_worth,
    COUNT(DISTINCT la.id) AS total_loan_applications,
    COUNT(DISTINCT CASE WHEN la.status = 'approved' THEN la.id END) AS approved_loans,
    SUM(CASE WHEN la.status IN ('approved','disbursed') THEN la.approved_amount ELSE 0 END) AS total_loan_amount,
    COUNT(DISTINCT t.id) AS total_transactions,
    p.total_value AS portfolio_value,
    p.returns_pct AS portfolio_returns
FROM users u
LEFT JOIN financial_profiles fp ON fp.user_id = u.id
LEFT JOIN loan_applications la ON la.user_id = u.id
LEFT JOIN transactions t ON t.user_id = u.id
LEFT JOIN portfolios p ON p.user_id = u.id
WHERE u.is_active = TRUE
GROUP BY u.id, u.full_name, u.subscription, fp.monthly_income, fp.monthly_expenses,
         fp.monthly_savings, fp.credit_score, fp.risk_tolerance, fp.net_worth,
         p.total_value, p.returns_pct;

-- Monthly spending analysis view
CREATE VIEW monthly_spending_analysis AS
SELECT
    user_id,
    DATE_TRUNC('month', transaction_date) AS month,
    category,
    SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END) AS total_income,
    SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END) AS total_expenses,
    COUNT(*) AS transaction_count
FROM transactions
GROUP BY user_id, DATE_TRUNC('month', transaction_date), category;

-- ─── SEED DATA: DEMO TRANSACTIONS ────────────────────────────────────────────
-- Run this to populate demo data after inserting a test user
-- INSERT INTO transactions (user_id, type, amount, category, description, transaction_date)
-- SELECT
--   'your-user-uuid',
--   CASE WHEN random() < 0.2 THEN 'income' ELSE 'expense' END,
--   (random() * 5000 + 100)::DECIMAL(10,2),
--   (ARRAY['food','transport','utilities','entertainment','salary','medical'])[ceil(random()*6)::int],
--   'Demo transaction',
--   CURRENT_DATE - (generate_series * interval '1 day')
-- FROM generate_series(1, 90);

-- ─── FUNCTIONS ───────────────────────────────────────────────────────────────
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();
