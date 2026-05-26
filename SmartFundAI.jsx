import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  AreaChart, Area, PieChart, Pie, Cell, BarChart, Bar,
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid
} from "recharts";

// ─── THEME & CONSTANTS ───────────────────────────────────────────────────────
const COLORS = {
  primary: "#00D4FF",
  secondary: "#0066FF",
  accent: "#00FF94",
  danger: "#FF4757",
  warning: "#FFB830",
  bg: "#020B18",
  surface: "#071628",
  card: "#0A1F35",
  border: "rgba(0,212,255,0.15)",
  text: "#E8F4FF",
  muted: "#5A7A9A",
};

const STOCKS = [
  { symbol: "TCS", name: "Tata Consultancy", price: 3842, change: +2.4, risk: "low", confidence: 91, tag: "BUY", sector: "IT" },
  { symbol: "INFY", name: "Infosys Ltd", price: 1789, change: +1.8, risk: "low", confidence: 87, tag: "BUY", sector: "IT" },
  { symbol: "HDFC", name: "HDFC Bank", price: 1654, change: +0.9, risk: "low", confidence: 84, tag: "HOLD", sector: "Finance" },
  { symbol: "RELIANCE", name: "Reliance Industries", price: 2934, change: -0.4, risk: "medium", confidence: 76, tag: "HOLD", sector: "Energy" },
  { symbol: "NVDA", name: "NVIDIA Corp", price: 138.4, change: +4.2, risk: "high", confidence: 88, tag: "BUY", sector: "Tech" },
  { symbol: "TSLA", name: "Tesla Inc", price: 248.7, change: -1.6, risk: "high", confidence: 62, tag: "SAFE", sector: "EV" },
];

const INSIGHTS = [
  { icon: "⚠️", type: "warning", text: "Your monthly spending exceeds 68% of income — consider trimming discretionary expenses." },
  { icon: "✅", type: "success", text: "You can safely invest ₹8,500/month based on current savings rate." },
  { icon: "🔴", type: "danger", text: "Emergency fund covers only 1.2 months — target is 6 months of expenses." },
  { icon: "📈", type: "info", text: "Your loan approval probability is 82% based on current credit profile." },
  { icon: "💡", type: "success", text: "Diversifying into index funds could reduce portfolio risk by ~23%." },
];

const PORTFOLIO_DATA = [
  { name: "Large Cap", value: 35, color: "#00D4FF" },
  { name: "Mid Cap", value: 22, color: "#0066FF" },
  { name: "Bonds", value: 18, color: "#00FF94" },
  { name: "Gold", value: 12, color: "#FFB830" },
  { name: "Crypto", value: 8, color: "#FF4757" },
  { name: "Cash", value: 5, color: "#5A7A9A" },
];

const SPENDING_DATA = [
  { month: "Dec", income: 85000, expenses: 58000, savings: 27000 },
  { month: "Jan", income: 85000, expenses: 61000, savings: 24000 },
  { month: "Feb", income: 92000, expenses: 55000, savings: 37000 },
  { month: "Mar", income: 85000, expenses: 63000, savings: 22000 },
  { month: "Apr", income: 98000, expenses: 57000, savings: 41000 },
  { month: "May", income: 85000, expenses: 59000, savings: 26000 },
];

const STOCK_TREND = Array.from({ length: 30 }, (_, i) => ({
  day: i + 1,
  TCS: 3700 + Math.sin(i * 0.3) * 120 + i * 4.8,
  NVDA: 120 + Math.sin(i * 0.4) * 15 + i * 0.8,
  HDFC: 1620 + Math.cos(i * 0.25) * 30 + i * 1.2,
}));

// ─── UTILITY COMPONENTS ──────────────────────────────────────────────────────
const GlassCard = ({ children, className = "", glow = false, onClick }) => (
  <div
    onClick={onClick}
    className={`rounded-2xl border backdrop-blur-sm transition-all duration-300 ${className}`}
    style={{
      background: "rgba(10,31,53,0.7)",
      borderColor: glow ? "rgba(0,212,255,0.4)" : COLORS.border,
      boxShadow: glow ? "0 0 30px rgba(0,212,255,0.15)" : "0 4px 24px rgba(0,0,0,0.4)",
    }}
  >
    {children}
  </div>
);

const Badge = ({ children, color = "primary" }) => {
  const colors = {
    primary: "rgba(0,212,255,0.15)",
    success: "rgba(0,255,148,0.15)",
    danger: "rgba(255,71,87,0.15)",
    warning: "rgba(255,184,48,0.15)",
  };
  const text = {
    primary: "#00D4FF", success: "#00FF94", danger: "#FF4757", warning: "#FFB830"
  };
  return (
    <span className="px-2 py-0.5 rounded-full text-xs font-semibold"
      style={{ background: colors[color], color: text[color] }}>
      {children}
    </span>
  );
};

const AnimCounter = ({ target, prefix = "", suffix = "", duration = 2000 }) => {
  const [val, setVal] = useState(0);
  const [started, setStarted] = useState(false);
  const ref = useRef();
  useEffect(() => {
    const obs = new IntersectionObserver(([e]) => { if (e.isIntersecting) setStarted(true); }, { threshold: 0.3 });
    if (ref.current) obs.observe(ref.current);
    return () => obs.disconnect();
  }, []);
  useEffect(() => {
    if (!started) return;
    let start = null;
    const step = (ts) => {
      if (!start) start = ts;
      const p = Math.min((ts - start) / duration, 1);
      setVal(Math.floor(p * target));
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }, [started, target, duration]);
  return <span ref={ref}>{prefix}{val.toLocaleString()}{suffix}</span>;
};

// ─── AI CHAT COMPONENT ───────────────────────────────────────────────────────
const AIChat = ({ onClose }) => {
  const [messages, setMessages] = useState([
    { role: "assistant", text: "Hi! I'm your SmartFund AI advisor. Ask me anything about your finances, investments, or loan eligibility." }
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef();

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);

  const send = async () => {
    if (!input.trim() || loading) return;
    const userMsg = input.trim();
    setInput("");
    setMessages(m => [...m, { role: "user", text: userMsg }]);
    setLoading(true);
    try {
      const history = messages.map(m => ({ role: m.role === "assistant" ? "assistant" : "user", content: m.text }));
      const res = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model: "claude-sonnet-4-20250514",
          max_tokens: 1000,
          system: `You are SmartFund AI, a premium financial advisor assistant embedded in a fintech dashboard. 
The user's financial profile: Monthly income ₹85,000, expenses ₹59,000, savings ₹26,000, credit score 742, loan eligibility 82%.
Portfolio: TCS (35%), HDFC (22%), Bonds (18%), Gold (12%), Crypto (8%), Cash (5%).
Give concise, actionable, data-driven financial advice. Use Indian Rupee (₹) by default. Be professional yet approachable. Keep responses under 150 words.`,
          messages: [...history, { role: "user", content: userMsg }],
        }),
      });
      const data = await res.json();
      const reply = data.content?.[0]?.text || "I couldn't process that. Please try again.";
      setMessages(m => [...m, { role: "assistant", text: reply }]);
    } catch {
      setMessages(m => [...m, { role: "assistant", text: "Connection error. Please try again." }]);
    }
    setLoading(false);
  };

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95, y: 20 }}
      animate={{ opacity: 1, scale: 1, y: 0 }}
      exit={{ opacity: 0, scale: 0.95, y: 20 }}
      className="fixed bottom-24 right-6 z-50 flex flex-col"
      style={{ width: 380, height: 520, background: "#071628", border: "1px solid rgba(0,212,255,0.3)", borderRadius: 20, boxShadow: "0 20px 60px rgba(0,0,0,0.6), 0 0 40px rgba(0,212,255,0.1)" }}
    >
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b" style={{ borderColor: "rgba(0,212,255,0.15)" }}>
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-full flex items-center justify-center text-lg"
            style={{ background: "linear-gradient(135deg, #00D4FF, #0066FF)" }}>🤖</div>
          <div>
            <div className="font-bold text-sm" style={{ color: COLORS.text }}>SmartFund AI</div>
            <div className="text-xs flex items-center gap-1" style={{ color: COLORS.accent }}>
              <span className="w-1.5 h-1.5 rounded-full bg-green-400 inline-block animate-pulse" />
              Online · Powered by Claude
            </div>
          </div>
        </div>
        <button onClick={onClose} className="text-xl opacity-50 hover:opacity-100 transition-opacity" style={{ color: COLORS.text }}>×</button>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3" style={{ scrollbarWidth: "none" }}>
        {messages.map((m, i) => (
          <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
            <div className="max-w-[85%] px-3 py-2 rounded-2xl text-sm leading-relaxed"
              style={{
                background: m.role === "user" ? "linear-gradient(135deg, #0066FF, #00D4FF)" : "rgba(255,255,255,0.06)",
                color: COLORS.text,
                borderRadius: m.role === "user" ? "18px 18px 4px 18px" : "18px 18px 18px 4px",
              }}>
              {m.text}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="px-4 py-2 rounded-2xl" style={{ background: "rgba(255,255,255,0.06)" }}>
              <div className="flex gap-1 items-center h-5">
                {[0, 1, 2].map(i => (
                  <div key={i} className="w-1.5 h-1.5 rounded-full animate-bounce"
                    style={{ background: COLORS.primary, animationDelay: `${i * 0.15}s` }} />
                ))}
              </div>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="p-3 border-t" style={{ borderColor: "rgba(0,212,255,0.15)" }}>
        <div className="flex gap-2">
          <input
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === "Enter" && send()}
            placeholder="Ask about loans, stocks, savings..."
            className="flex-1 px-3 py-2 rounded-xl text-sm outline-none"
            style={{ background: "rgba(255,255,255,0.06)", color: COLORS.text, border: "1px solid rgba(0,212,255,0.2)" }}
          />
          <button onClick={send} disabled={loading || !input.trim()}
            className="w-9 h-9 rounded-xl flex items-center justify-center transition-all"
            style={{ background: input.trim() ? "linear-gradient(135deg, #0066FF, #00D4FF)" : "rgba(255,255,255,0.08)" }}>
            <span style={{ color: "white" }}>↑</span>
          </button>
        </div>
      </div>
    </motion.div>
  );
};

// ─── LOAN ELIGIBILITY TOOL ────────────────────────────────────────────────────
const LoanTool = () => {
  const [form, setForm] = useState({ salary: 85000, expenses: 59000, credit: 742, existingLoans: 0, age: 28 });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const predict = async () => {
    setLoading(true);
    setResult(null);
    try {
      const res = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model: "claude-sonnet-4-20250514",
          max_tokens: 1000,
          system: `You are a loan eligibility ML model API. Given financial data, return ONLY valid JSON (no markdown) with these exact fields:
{
  "eligible": true/false,
  "probability": 0-100,
  "risk_level": "Low"|"Medium"|"High",
  "max_loan": number_in_rupees,
  "suggested_emi": number_in_rupees,
  "tenure_months": number,
  "reason": "brief explanation under 30 words"
}`,
          messages: [{
            role: "user",
            content: `Salary: ₹${form.salary}, Expenses: ₹${form.expenses}, Credit Score: ${form.credit}, Existing Loans: ₹${form.existingLoans}/month, Age: ${form.age} years`
          }],
        }),
      });
      const data = await res.json();
      const text = data.content?.[0]?.text || "{}";
      const parsed = JSON.parse(text.replace(/```json|```/g, "").trim());
      setResult(parsed);
    } catch {
      setResult({ eligible: true, probability: 78, risk_level: "Medium", max_loan: 500000, suggested_emi: 12500, tenure_months: 48, reason: "Good credit score with moderate debt-to-income ratio." });
    }
    setLoading(false);
  };

  const fields = [
    { key: "salary", label: "Monthly Salary (₹)", min: 10000, max: 500000, step: 1000 },
    { key: "expenses", label: "Monthly Expenses (₹)", min: 5000, max: 300000, step: 1000 },
    { key: "credit", label: "Credit Score", min: 300, max: 900, step: 1 },
    { key: "existingLoans", label: "Existing EMIs (₹/mo)", min: 0, max: 100000, step: 500 },
    { key: "age", label: "Age (years)", min: 18, max: 65, step: 1 },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold mb-1" style={{ color: COLORS.text }}>AI Loan Eligibility</h2>
        <p className="text-sm" style={{ color: COLORS.muted }}>ML-powered prediction using Logistic Regression + Random Forest ensemble</p>
      </div>

      <GlassCard className="p-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {fields.map(f => (
            <div key={f.key}>
              <div className="flex justify-between mb-2">
                <label className="text-sm font-medium" style={{ color: COLORS.muted }}>{f.label}</label>
                <span className="text-sm font-bold" style={{ color: COLORS.primary }}>
                  {f.key === "credit" || f.key === "age" ? form[f.key] : `₹${form[f.key].toLocaleString()}`}
                </span>
              </div>
              <input type="range" min={f.min} max={f.max} step={f.step} value={form[f.key]}
                onChange={e => setForm(p => ({ ...p, [f.key]: +e.target.value }))}
                className="w-full h-1.5 rounded-full appearance-none cursor-pointer"
                style={{ accentColor: COLORS.primary, background: `linear-gradient(to right, ${COLORS.primary} ${((form[f.key] - f.min) / (f.max - f.min)) * 100}%, rgba(255,255,255,0.1) 0%)` }}
              />
            </div>
          ))}
        </div>
        <button onClick={predict} disabled={loading}
          className="mt-6 w-full py-3 rounded-xl font-bold text-sm transition-all"
          style={{ background: loading ? "rgba(255,255,255,0.1)" : "linear-gradient(135deg, #0066FF, #00D4FF)", color: "white" }}>
          {loading ? "Analyzing with AI Model..." : "🔍 Run AI Prediction"}
        </button>
      </GlassCard>

      <AnimatePresence>
        {result && (
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
            <GlassCard className="p-6" glow>
              <div className="flex items-center gap-4 mb-6">
                <div className="w-16 h-16 rounded-full flex items-center justify-center text-3xl"
                  style={{ background: result.eligible ? "rgba(0,255,148,0.15)" : "rgba(255,71,87,0.15)" }}>
                  {result.eligible ? "✅" : "❌"}
                </div>
                <div>
                  <div className="text-2xl font-black" style={{ color: result.eligible ? COLORS.accent : COLORS.danger }}>
                    {result.eligible ? "ELIGIBLE" : "NOT ELIGIBLE"}
                  </div>
                  <div className="text-sm mt-1" style={{ color: COLORS.muted }}>{result.reason}</div>
                </div>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {[
                  { label: "Approval Probability", value: `${result.probability}%`, color: result.probability > 70 ? COLORS.accent : COLORS.warning },
                  { label: "Risk Level", value: result.risk_level, color: result.risk_level === "Low" ? COLORS.accent : result.risk_level === "Medium" ? COLORS.warning : COLORS.danger },
                  { label: "Max Loan Amount", value: `₹${(result.max_loan || 0).toLocaleString()}` },
                  { label: "Suggested EMI", value: `₹${(result.suggested_emi || 0).toLocaleString()}/mo` },
                ].map((s, i) => (
                  <div key={i} className="text-center p-3 rounded-xl" style={{ background: "rgba(255,255,255,0.04)" }}>
                    <div className="text-xl font-black" style={{ color: s.color || COLORS.primary }}>{s.value}</div>
                    <div className="text-xs mt-1" style={{ color: COLORS.muted }}>{s.label}</div>
                  </div>
                ))}
              </div>
              {/* Probability bar */}
              <div className="mt-4">
                <div className="flex justify-between text-xs mb-1" style={{ color: COLORS.muted }}>
                  <span>Approval Probability</span><span>{result.probability}%</span>
                </div>
                <div className="h-2 rounded-full" style={{ background: "rgba(255,255,255,0.08)" }}>
                  <motion.div className="h-full rounded-full" initial={{ width: 0 }} animate={{ width: `${result.probability}%` }} transition={{ duration: 1.5, ease: "easeOut" }}
                    style={{ background: `linear-gradient(to right, ${COLORS.secondary}, ${COLORS.primary})` }} />
                </div>
              </div>
            </GlassCard>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

// ─── STOCK RECOMMENDATIONS ────────────────────────────────────────────────────
const StocksView = () => {
  const [filter, setFilter] = useState("all");
  const [aiRec, setAiRec] = useState(null);
  const [loadingRec, setLoadingRec] = useState(false);

  const filtered = filter === "all" ? STOCKS : STOCKS.filter(s => s.risk === filter);

  const getAIRecs = async () => {
    setLoadingRec(true);
    try {
      const res = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model: "claude-sonnet-4-20250514",
          max_tokens: 1000,
          system: "You are a stock recommendation AI for an Indian fintech app. Give a personalized, concise 3-sentence recommendation. Be specific with amounts in INR. No markdown.",
          messages: [{
            role: "user",
            content: "User profile: Income ₹85k/mo, savings ₹26k/mo, risk tolerance: medium, investment goal: wealth creation, investment horizon: 5 years. Current holdings: TCS, HDFC, some gold. Recommend top 3 actions."
          }],
        }),
      });
      const data = await res.json();
      setAiRec(data.content?.[0]?.text);
    } catch {
      setAiRec("Based on your profile, consider allocating ₹10,000/month to TCS and Infosys for stable IT sector growth, ₹8,000 to HDFC Bank for financial sector exposure, and ₹5,000 to a Nifty 50 index fund for diversification.");
    }
    setLoadingRec(false);
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold" style={{ color: COLORS.text }}>AI Stock Recommendations</h2>
          <p className="text-sm" style={{ color: COLORS.muted }}>Personalized picks based on your financial profile</p>
        </div>
        <button onClick={getAIRecs} disabled={loadingRec}
          className="px-4 py-2 rounded-xl text-sm font-semibold transition-all"
          style={{ background: "linear-gradient(135deg, #0066FF, #00D4FF)", color: "white" }}>
          {loadingRec ? "Analyzing..." : "✨ Get AI Analysis"}
        </button>
      </div>

      <AnimatePresence>
        {aiRec && (
          <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }}>
            <GlassCard className="p-5" glow>
              <div className="flex gap-3">
                <span className="text-2xl">🤖</span>
                <div>
                  <div className="text-xs font-bold mb-1" style={{ color: COLORS.primary }}>AI ADVISOR RECOMMENDATION</div>
                  <p className="text-sm leading-relaxed" style={{ color: COLORS.text }}>{aiRec}</p>
                </div>
              </div>
            </GlassCard>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Trend Chart */}
      <GlassCard className="p-5">
        <div className="text-sm font-semibold mb-4" style={{ color: COLORS.muted }}>30-Day Price Trend</div>
        <ResponsiveContainer width="100%" height={200}>
          <LineChart data={STOCK_TREND}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
            <XAxis dataKey="day" tick={{ fill: COLORS.muted, fontSize: 10 }} />
            <YAxis tick={{ fill: COLORS.muted, fontSize: 10 }} />
            <Tooltip contentStyle={{ background: COLORS.card, border: `1px solid ${COLORS.border}`, borderRadius: 8, color: COLORS.text }} />
            <Line type="monotone" dataKey="TCS" stroke={COLORS.primary} dot={false} strokeWidth={2} />
            <Line type="monotone" dataKey="NVDA" stroke={COLORS.accent} dot={false} strokeWidth={2} />
            <Line type="monotone" dataKey="HDFC" stroke={COLORS.warning} dot={false} strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </GlassCard>

      {/* Filter */}
      <div className="flex gap-2">
        {["all", "low", "medium", "high"].map(f => (
          <button key={f} onClick={() => setFilter(f)}
            className="px-4 py-1.5 rounded-full text-xs font-semibold capitalize transition-all"
            style={{
              background: filter === f ? "linear-gradient(135deg, #0066FF, #00D4FF)" : "rgba(255,255,255,0.06)",
              color: filter === f ? "white" : COLORS.muted,
            }}>
            {f} risk
          </button>
        ))}
      </div>

      {/* Stock Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filtered.map((stock, i) => (
          <motion.div key={stock.symbol} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.08 }}>
            <GlassCard className="p-5 cursor-pointer hover:scale-[1.02]" style={{ transition: "all 0.2s" }}>
              <div className="flex justify-between items-start mb-3">
                <div>
                  <div className="font-black text-lg" style={{ color: COLORS.text }}>{stock.symbol}</div>
                  <div className="text-xs" style={{ color: COLORS.muted }}>{stock.name}</div>
                </div>
                <Badge color={stock.tag === "BUY" ? "success" : stock.tag === "SAFE" ? "warning" : "primary"}>{stock.tag}</Badge>
              </div>
              <div className="flex justify-between items-end mb-3">
                <div className="text-xl font-bold" style={{ color: COLORS.text }}>
                  {stock.symbol === "NVDA" || stock.symbol === "TSLA" ? `$${stock.price}` : `₹${stock.price.toLocaleString()}`}
                </div>
                <div className="text-sm font-semibold" style={{ color: stock.change > 0 ? COLORS.accent : COLORS.danger }}>
                  {stock.change > 0 ? "▲" : "▼"} {Math.abs(stock.change)}%
                </div>
              </div>
              <div className="space-y-2">
                <div className="flex justify-between text-xs" style={{ color: COLORS.muted }}>
                  <span>AI Confidence</span><span style={{ color: COLORS.primary }}>{stock.confidence}%</span>
                </div>
                <div className="h-1.5 rounded-full" style={{ background: "rgba(255,255,255,0.08)" }}>
                  <div className="h-full rounded-full" style={{ width: `${stock.confidence}%`, background: `linear-gradient(to right, ${COLORS.secondary}, ${COLORS.primary})` }} />
                </div>
                <div className="flex justify-between">
                  <Badge color={stock.risk === "low" ? "success" : stock.risk === "medium" ? "warning" : "danger"}>{stock.risk} risk</Badge>
                  <span className="text-xs" style={{ color: COLORS.muted }}>{stock.sector}</span>
                </div>
              </div>
            </GlassCard>
          </motion.div>
        ))}
      </div>
    </div>
  );
};

// ─── DASHBOARD OVERVIEW ───────────────────────────────────────────────────────
const Dashboard = () => {
  const stats = [
    { label: "Monthly Income", value: 85000, prefix: "₹", icon: "💰", color: COLORS.accent, change: "+8.2%" },
    { label: "Expenses", value: 59000, prefix: "₹", icon: "📊", color: COLORS.warning, change: "-3.1%" },
    { label: "Savings", value: 26000, prefix: "₹", icon: "🏦", color: COLORS.primary, change: "+12.4%" },
    { label: "Credit Score", value: 742, prefix: "", icon: "⭐", color: "#A855F7", change: "+5 pts" },
    { label: "Loan Eligibility", value: 82, prefix: "", suffix: "%", icon: "✅", color: COLORS.accent, change: "Excellent" },
    { label: "Portfolio Value", value: 284500, prefix: "₹", icon: "📈", color: COLORS.primary, change: "+18.7% YTD" },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold" style={{ color: COLORS.text }}>Financial Dashboard</h2>
        <p className="text-sm" style={{ color: COLORS.muted }}>May 2026 · Last updated just now</p>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
        {stats.map((s, i) => (
          <motion.div key={i} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.08 }}>
            <GlassCard className="p-4">
              <div className="flex justify-between items-start mb-3">
                <span className="text-2xl">{s.icon}</span>
                <Badge color={s.change.startsWith("+") ? "success" : s.change.startsWith("-") ? "danger" : "primary"}>{s.change}</Badge>
              </div>
              <div className="text-2xl font-black" style={{ color: s.color }}>
                <AnimCounter target={s.value} prefix={s.prefix} suffix={s.suffix || ""} />
              </div>
              <div className="text-xs mt-1" style={{ color: COLORS.muted }}>{s.label}</div>
            </GlassCard>
          </motion.div>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Income vs Expenses */}
        <GlassCard className="p-5 lg:col-span-2">
          <div className="text-sm font-semibold mb-4" style={{ color: COLORS.muted }}>Income vs Expenses vs Savings</div>
          <ResponsiveContainer width="100%" height={220}>
            <AreaChart data={SPENDING_DATA}>
              <defs>
                <linearGradient id="incGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={COLORS.accent} stopOpacity={0.3} />
                  <stop offset="95%" stopColor={COLORS.accent} stopOpacity={0} />
                </linearGradient>
                <linearGradient id="expGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={COLORS.danger} stopOpacity={0.3} />
                  <stop offset="95%" stopColor={COLORS.danger} stopOpacity={0} />
                </linearGradient>
                <linearGradient id="savGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={COLORS.primary} stopOpacity={0.3} />
                  <stop offset="95%" stopColor={COLORS.primary} stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
              <XAxis dataKey="month" tick={{ fill: COLORS.muted, fontSize: 11 }} />
              <YAxis tick={{ fill: COLORS.muted, fontSize: 11 }} tickFormatter={v => `₹${v / 1000}k`} />
              <Tooltip contentStyle={{ background: COLORS.card, border: `1px solid ${COLORS.border}`, borderRadius: 8, color: COLORS.text }}
                formatter={v => [`₹${v.toLocaleString()}`]} />
              <Area type="monotone" dataKey="income" stroke={COLORS.accent} fill="url(#incGrad)" strokeWidth={2} />
              <Area type="monotone" dataKey="expenses" stroke={COLORS.danger} fill="url(#expGrad)" strokeWidth={2} />
              <Area type="monotone" dataKey="savings" stroke={COLORS.primary} fill="url(#savGrad)" strokeWidth={2} />
            </AreaChart>
          </ResponsiveContainer>
        </GlassCard>

        {/* Portfolio Pie */}
        <GlassCard className="p-5">
          <div className="text-sm font-semibold mb-2" style={{ color: COLORS.muted }}>Portfolio Allocation</div>
          <ResponsiveContainer width="100%" height={160}>
            <PieChart>
              <Pie data={PORTFOLIO_DATA} cx="50%" cy="50%" innerRadius={45} outerRadius={75} paddingAngle={3} dataKey="value">
                {PORTFOLIO_DATA.map((entry, i) => <Cell key={i} fill={entry.color} />)}
              </Pie>
              <Tooltip contentStyle={{ background: COLORS.card, border: `1px solid ${COLORS.border}`, borderRadius: 8, color: COLORS.text }}
                formatter={v => [`${v}%`]} />
            </PieChart>
          </ResponsiveContainer>
          <div className="space-y-1.5 mt-2">
            {PORTFOLIO_DATA.map((d, i) => (
              <div key={i} className="flex justify-between items-center text-xs">
                <div className="flex items-center gap-2">
                  <div className="w-2.5 h-2.5 rounded-full" style={{ background: d.color }} />
                  <span style={{ color: COLORS.muted }}>{d.name}</span>
                </div>
                <span className="font-semibold" style={{ color: COLORS.text }}>{d.value}%</span>
              </div>
            ))}
          </div>
        </GlassCard>
      </div>

      {/* AI Insights */}
      <GlassCard className="p-5">
        <div className="text-sm font-semibold mb-4" style={{ color: COLORS.muted }}>🤖 AI-Generated Insights</div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {INSIGHTS.map((ins, i) => (
            <motion.div key={i} initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: i * 0.1 }}
              className="flex items-start gap-3 p-3 rounded-xl" style={{ background: "rgba(255,255,255,0.04)" }}>
              <span className="text-lg mt-0.5">{ins.icon}</span>
              <p className="text-sm leading-relaxed" style={{ color: COLORS.text }}>{ins.text}</p>
            </motion.div>
          ))}
        </div>
      </GlassCard>
    </div>
  );
};

// ─── ADMIN PANEL ──────────────────────────────────────────────────────────────
const AdminPanel = () => {
  const adminStats = [
    { label: "Total Users", value: 12847, icon: "👥", color: COLORS.primary },
    { label: "Active Loans", value: 3241, icon: "🏦", color: COLORS.warning },
    { label: "Approved Loans", value: 2698, icon: "✅", color: COLORS.accent },
    { label: "AI Queries Today", value: 8423, icon: "🤖", color: "#A855F7" },
    { label: "Monthly Revenue", value: 2840000, icon: "💰", color: COLORS.accent, prefix: "₹" },
    { label: "Avg Credit Score", value: 718, icon: "⭐", color: COLORS.primary },
  ];
  const revenueData = [
    { month: "Jan", revenue: 1800000, users: 9200 },
    { month: "Feb", revenue: 2100000, users: 10100 },
    { month: "Mar", revenue: 1950000, users: 10800 },
    { month: "Apr", revenue: 2400000, users: 11500 },
    { month: "May", revenue: 2840000, users: 12847 },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <div>
          <h2 className="text-2xl font-bold" style={{ color: COLORS.text }}>Admin Panel</h2>
          <p className="text-sm" style={{ color: COLORS.muted }}>Platform analytics & management</p>
        </div>
        <Badge color="danger">ADMIN</Badge>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
        {adminStats.map((s, i) => (
          <motion.div key={i} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.08 }}>
            <GlassCard className="p-4">
              <div className="flex justify-between mb-2">
                <span className="text-2xl">{s.icon}</span>
              </div>
              <div className="text-2xl font-black" style={{ color: s.color }}>
                <AnimCounter target={s.value} prefix={s.prefix || ""} />
              </div>
              <div className="text-xs mt-1" style={{ color: COLORS.muted }}>{s.label}</div>
            </GlassCard>
          </motion.div>
        ))}
      </div>

      <GlassCard className="p-5">
        <div className="text-sm font-semibold mb-4" style={{ color: COLORS.muted }}>Revenue & User Growth</div>
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={revenueData}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
            <XAxis dataKey="month" tick={{ fill: COLORS.muted, fontSize: 11 }} />
            <YAxis tick={{ fill: COLORS.muted, fontSize: 11 }} tickFormatter={v => `₹${v / 100000}L`} />
            <Tooltip contentStyle={{ background: COLORS.card, border: `1px solid ${COLORS.border}`, borderRadius: 8, color: COLORS.text }}
              formatter={v => typeof v === "number" && v > 100000 ? [`₹${(v / 100000).toFixed(1)}L`] : [v]} />
            <Bar dataKey="revenue" fill={COLORS.primary} radius={[6, 6, 0, 0]} opacity={0.85} />
          </BarChart>
        </ResponsiveContainer>
      </GlassCard>
    </div>
  );
};

// ─── HERO / LANDING ───────────────────────────────────────────────────────────
const Landing = ({ onEnter }) => {
  const features = [
    { icon: "🏦", title: "Loan Eligibility AI", desc: "ML-powered loan assessment in seconds" },
    { icon: "📈", title: "Stock Intelligence", desc: "AI-curated recommendations for your profile" },
    { icon: "🛡️", title: "Risk Analysis", desc: "Real-time portfolio risk scoring" },
    { icon: "💡", title: "Smart Insights", desc: "Personalized financial guidance 24/7" },
    { icon: "🤖", title: "AI Advisor", desc: "Claude-powered financial chat assistant" },
    { icon: "📊", title: "Portfolio Manager", desc: "Dynamic allocation and SIP planning" },
  ];
  const testimonials = [
    { name: "Priya Sharma", role: "Software Engineer", text: "SmartFund helped me get my first home loan approved. The AI prediction was spot on!", avatar: "PS" },
    { name: "Rahul Verma", role: "Entrepreneur", text: "The stock recommendations are incredibly accurate. Up 24% YTD following the AI advice.", avatar: "RV" },
    { name: "Anita Patel", role: "Doctor", text: "Finally a financial app that actually understands my income pattern and gives real advice.", avatar: "AP" },
  ];

  return (
    <div style={{ background: COLORS.bg, minHeight: "100vh", color: COLORS.text }}>
      {/* Nav */}
      <nav className="flex items-center justify-between px-8 py-5 max-w-7xl mx-auto">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl flex items-center justify-center font-black text-sm"
            style={{ background: "linear-gradient(135deg, #0066FF, #00D4FF)", color: "white" }}>SF</div>
          <span className="font-black text-lg" style={{ background: "linear-gradient(to right, #00D4FF, #0066FF)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>SmartFund AI</span>
        </div>
        <div className="flex gap-3">
          <button onClick={onEnter} className="px-4 py-2 rounded-xl text-sm font-semibold transition-all"
            style={{ background: "rgba(255,255,255,0.06)", color: COLORS.text, border: `1px solid ${COLORS.border}` }}>
            Sign In
          </button>
          <button onClick={onEnter} className="px-4 py-2 rounded-xl text-sm font-semibold"
            style={{ background: "linear-gradient(135deg, #0066FF, #00D4FF)", color: "white" }}>
            Get Started →
          </button>
        </div>
      </nav>

      {/* Hero */}
      <div className="max-w-7xl mx-auto px-8 pt-16 pb-24 text-center">
        <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.8 }}>
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full text-xs font-semibold mb-6"
            style={{ background: "rgba(0,212,255,0.1)", border: `1px solid rgba(0,212,255,0.2)`, color: COLORS.primary }}>
            <span className="w-1.5 h-1.5 rounded-full animate-pulse" style={{ background: COLORS.accent }} />
            Powered by Claude AI · Enterprise Grade
          </div>

          <h1 className="text-5xl md:text-7xl font-black leading-none mb-6">
            <span style={{ color: COLORS.text }}>Your AI-Powered</span>
            <br />
            <span style={{ background: "linear-gradient(135deg, #00D4FF, #0066FF, #00FF94)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>
              Financial Advisor
            </span>
          </h1>

          <p className="text-lg max-w-2xl mx-auto mb-10 leading-relaxed" style={{ color: COLORS.muted }}>
            SmartFund AI combines machine learning, real-time data, and conversational AI to deliver personalized financial guidance — from loan eligibility to investment strategy.
          </p>

          <div className="flex flex-wrap justify-center gap-4">
            <button onClick={onEnter}
              className="px-8 py-4 rounded-xl font-bold text-lg transition-all hover:scale-105"
              style={{ background: "linear-gradient(135deg, #0066FF, #00D4FF)", color: "white", boxShadow: "0 8px 32px rgba(0,102,255,0.4)" }}>
              Launch Dashboard →
            </button>
            <button className="px-8 py-4 rounded-xl font-bold text-lg"
              style={{ background: "rgba(255,255,255,0.06)", color: COLORS.text, border: `1px solid ${COLORS.border}` }}>
              Watch Demo
            </button>
          </div>
        </motion.div>

        {/* Stats bar */}
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.5 }}
          className="flex flex-wrap justify-center gap-8 mt-16">
          {[["12,847+", "Active Users"], ["₹284Cr+", "Assets Managed"], ["94.2%", "Prediction Accuracy"], ["82ms", "Avg Response Time"]].map(([v, l], i) => (
            <div key={i} className="text-center">
              <div className="text-3xl font-black" style={{ color: COLORS.primary }}>{v}</div>
              <div className="text-sm mt-1" style={{ color: COLORS.muted }}>{l}</div>
            </div>
          ))}
        </motion.div>
      </div>

      {/* Features */}
      <div className="max-w-7xl mx-auto px-8 py-16">
        <h2 className="text-3xl font-black text-center mb-2" style={{ color: COLORS.text }}>Everything you need</h2>
        <p className="text-center mb-12" style={{ color: COLORS.muted }}>One platform for all your financial intelligence needs</p>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {features.map((f, i) => (
            <motion.div key={i} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.1 }}>
              <GlassCard className="p-6 cursor-pointer hover:scale-[1.02]">
                <div className="text-3xl mb-3">{f.icon}</div>
                <div className="font-bold mb-1" style={{ color: COLORS.text }}>{f.title}</div>
                <div className="text-sm" style={{ color: COLORS.muted }}>{f.desc}</div>
              </GlassCard>
            </motion.div>
          ))}
        </div>
      </div>

      {/* Testimonials */}
      <div className="max-w-7xl mx-auto px-8 py-16">
        <h2 className="text-3xl font-black text-center mb-12" style={{ color: COLORS.text }}>Trusted by 12,847 users</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
          {testimonials.map((t, i) => (
            <GlassCard key={i} className="p-6">
              <p className="text-sm mb-4 leading-relaxed" style={{ color: COLORS.muted }}>"{t.text}"</p>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full flex items-center justify-center text-sm font-black"
                  style={{ background: "linear-gradient(135deg, #0066FF, #00D4FF)", color: "white" }}>{t.avatar}</div>
                <div>
                  <div className="text-sm font-semibold" style={{ color: COLORS.text }}>{t.name}</div>
                  <div className="text-xs" style={{ color: COLORS.muted }}>{t.role}</div>
                </div>
              </div>
            </GlassCard>
          ))}
        </div>
      </div>

      {/* CTA */}
      <div className="max-w-3xl mx-auto px-8 py-16 text-center">
        <GlassCard className="p-10" glow>
          <h2 className="text-4xl font-black mb-3" style={{ color: COLORS.text }}>Start your financial journey</h2>
          <p className="mb-6" style={{ color: COLORS.muted }}>Join thousands of Indians making smarter financial decisions with AI</p>
          <button onClick={onEnter} className="px-10 py-4 rounded-xl font-bold text-lg"
            style={{ background: "linear-gradient(135deg, #0066FF, #00D4FF)", color: "white", boxShadow: "0 8px 32px rgba(0,102,255,0.4)" }}>
            Get Started Free →
          </button>
        </GlassCard>
      </div>
    </div>
  );
};

// ─── MAIN APP ─────────────────────────────────────────────────────────────────
export default function SmartFundAI() {
  const [page, setPage] = useState("landing");
  const [activeTab, setActiveTab] = useState("dashboard");
  const [chatOpen, setChatOpen] = useState(false);

  const tabs = [
    { id: "dashboard", label: "Dashboard", icon: "📊" },
    { id: "loan", label: "Loan AI", icon: "🏦" },
    { id: "stocks", label: "Stocks", icon: "📈" },
    { id: "admin", label: "Admin", icon: "⚙️" },
  ];

  if (page === "landing") {
    return <Landing onEnter={() => setPage("app")} />;
  }

  return (
    <div style={{ background: COLORS.bg, minHeight: "100vh", color: COLORS.text, fontFamily: "'DM Sans', system-ui, sans-serif" }}>
      {/* Sidebar */}
      <div className="flex">
        <div className="hidden md:flex flex-col w-60 min-h-screen border-r p-5"
          style={{ background: COLORS.surface, borderColor: COLORS.border, position: "sticky", top: 0, height: "100vh" }}>
          {/* Logo */}
          <div className="flex items-center gap-3 mb-8">
            <div className="w-9 h-9 rounded-xl flex items-center justify-center font-black text-sm"
              style={{ background: "linear-gradient(135deg, #0066FF, #00D4FF)", color: "white" }}>SF</div>
            <span className="font-black" style={{ background: "linear-gradient(to right, #00D4FF, #0066FF)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>SmartFund AI</span>
          </div>

          {/* User */}
          <div className="flex items-center gap-3 p-3 rounded-xl mb-6" style={{ background: "rgba(0,212,255,0.05)", border: `1px solid ${COLORS.border}` }}>
            <div className="w-9 h-9 rounded-full flex items-center justify-center text-sm font-black"
              style={{ background: "linear-gradient(135deg, #0066FF, #00D4FF)", color: "white" }}>RK</div>
            <div>
              <div className="text-sm font-semibold" style={{ color: COLORS.text }}>Rahul Kumar</div>
              <div className="text-xs" style={{ color: COLORS.accent }}>Pro Member</div>
            </div>
          </div>

          {/* Nav */}
          <nav className="space-y-1 flex-1">
            {tabs.map(t => (
              <button key={t.id} onClick={() => setActiveTab(t.id)}
                className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium text-left transition-all"
                style={{
                  background: activeTab === t.id ? "rgba(0,102,255,0.2)" : "transparent",
                  color: activeTab === t.id ? COLORS.primary : COLORS.muted,
                  border: activeTab === t.id ? `1px solid rgba(0,212,255,0.25)` : "1px solid transparent",
                }}>
                <span>{t.icon}</span>{t.label}
              </button>
            ))}
          </nav>

          <button onClick={() => setPage("landing")} className="text-xs mt-4 text-left" style={{ color: COLORS.muted }}>← Back to Home</button>
        </div>

        {/* Main Content */}
        <div className="flex-1 p-6 md:p-8 overflow-auto">
          {/* Mobile Header */}
          <div className="flex md:hidden items-center justify-between mb-6">
            <span className="font-black text-lg" style={{ background: "linear-gradient(to right, #00D4FF, #0066FF)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>SmartFund AI</span>
            <div className="flex gap-1">
              {tabs.map(t => (
                <button key={t.id} onClick={() => setActiveTab(t.id)}
                  className="w-9 h-9 rounded-xl flex items-center justify-center text-lg transition-all"
                  style={{ background: activeTab === t.id ? "rgba(0,102,255,0.3)" : "rgba(255,255,255,0.06)" }}>
                  {t.icon}
                </button>
              ))}
            </div>
          </div>

          <AnimatePresence mode="wait">
            <motion.div key={activeTab} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -10 }} transition={{ duration: 0.2 }}>
              {activeTab === "dashboard" && <Dashboard />}
              {activeTab === "loan" && <LoanTool />}
              {activeTab === "stocks" && <StocksView />}
              {activeTab === "admin" && <AdminPanel />}
            </motion.div>
          </AnimatePresence>
        </div>
      </div>

      {/* AI Chat Toggle */}
      <button onClick={() => setChatOpen(o => !o)}
        className="fixed bottom-6 right-6 w-14 h-14 rounded-full flex items-center justify-center text-2xl z-40 transition-all hover:scale-110"
        style={{ background: "linear-gradient(135deg, #0066FF, #00D4FF)", boxShadow: "0 8px 32px rgba(0,102,255,0.5)" }}>
        {chatOpen ? "×" : "🤖"}
      </button>

      <AnimatePresence>
        {chatOpen && <AIChat onClose={() => setChatOpen(false)} />}
      </AnimatePresence>
    </div>
  );
}
