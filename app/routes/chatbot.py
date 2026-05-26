"""SmartFund AI — AI Chatbot route"""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
import re

router = APIRouter()

# ─── INTELLIGENT RESPONSE RULES ──────────────────────────────────────────────
RESPONSES = [
    (r"invest|stock|equity|sip|mutual fund",
     "Based on your ₹27,500/month savings and medium risk profile, I recommend allocating ₹10,000/month to Nifty 50 index funds and ₹5,000 to TCS/Infosys SIP for long-term wealth creation."),
    (r"loan|borrow|emi|home loan|personal loan",
     "Your CIBIL score of 742 and stable income give you an 82% loan approval probability. You're eligible for up to ₹6.24 lakhs at 8.5% interest. Your suggested EMI would be ₹13,500/month for 48 months."),
    (r"risk|safe|volatile|risky",
     "Your current risk profile is Medium. With a DTI ratio of 32%, you have healthy financial headroom. I recommend keeping 60% in equity, 25% in debt instruments, and 15% in gold for optimal balance."),
    (r"saving|save|emergency|fund",
     "Your emergency fund of ₹45,000 covers only 1.6 months. I recommend building it to ₹3.45 lakhs (6 months). Start by directing ₹15,000/month to a liquid fund."),
    (r"credit|cibil|score",
     "Your CIBIL score is 742 — categorized as 'Good'. To reach 'Excellent' (750+), pay all EMIs on time, keep credit utilization below 30%, and avoid new credit applications for 6 months."),
    (r"expense|spend|budget|cost",
     "Your monthly expenses are ₹57,500 — 67.6% of your income. I recommend the 50/30/20 rule: 50% needs (₹42,500), 30% wants (₹25,500), 20% savings (₹17,000). Currently your savings rate is 32% — above target!"),
    (r"portfolio|allocation|diversif",
     "Your portfolio of ₹2.84 lakhs is growing at 18.7% YTD. I suggest increasing bond allocation from 18% to 25% to hedge against market corrections, and reducing crypto from 8% to 5%."),
    (r"tax|80c|deduction|nps|elss",
     "You can save up to ₹46,800 in taxes annually. Invest ₹1.5L in ELSS funds (80C), ₹50,000 in NPS (80CCD), and ₹25,000 in health insurance (80D). This reduces your taxable income by ₹2.25 lakhs."),
    (r"hello|hi|hey|good morning|good evening",
     "Hello! I'm SmartFund AI, your personal finance assistant. I can help with investments, loan eligibility, credit score improvement, and financial planning. What would you like to know?"),
    (r"thank|great|good|awesome|nice|helpful",
     "You're welcome! SmartFund AI is always here to guide your financial journey. Remember: consistent investing beats timing the market every time. Is there anything else I can help with?"),
    (r"retire|retirement|pension",
     "To retire comfortably at 55 (27 years away) with ₹50,000/month in today's money, you need a corpus of ₹4.2 crore (inflation-adjusted). Starting ₹15,000/month SIP in equity funds now can get you there at 12% CAGR."),
]

DEFAULT = "That's a great financial question. Based on your profile with income ₹85,000/month, credit score 742, and portfolio of ₹2.84 lakhs, I recommend focusing on consistent SIP investments and maintaining your emergency fund. Could you be more specific about what you'd like help with?"


class ChatMessage(BaseModel):
    message: str


def get_response(msg: str) -> str:
    msg_lower = msg.lower()
    for pattern, reply in RESPONSES:
        if re.search(pattern, msg_lower):
            return reply
    return DEFAULT


@router.get("/chatbot", response_class=HTMLResponse)
async def chatbot_page(request: Request):
    templates = request.app.state.templates
    template = templates.env.get_template("chatbot.html")
    content = template.render(request=request)
    return HTMLResponse(content)


@router.post("/api/chat")
async def chat_api(msg: ChatMessage):
    return JSONResponse({"reply": get_response(msg.message)})
