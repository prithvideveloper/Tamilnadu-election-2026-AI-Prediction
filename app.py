"""
Tamil Nadu 2026 — AI Election Prediction Backend
Flask REST API serving election data, CM polls, and AI-powered analysis.
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import random
import time
import os
from datetime import datetime, timezone

app = Flask(__name__, static_folder=".")
CORS(app)

# ── STATIC DATA STORE ────────────────────────────────────────────────────────

PARTIES = [
    {
        "id": "tvk",
        "name": "TVK",
        "fullName": "Tamil Vettri Kazhagam",
        "color": "#f7c948",
        "leader": "Vijay (Thalapathy)",
        "seats": 120,
        "seatsMin": 112,
        "seatsMax": 128,
        "voteShare": 32.4,
        "change": "+NEW",
        "changeValue": 0,
        "aiConfidence": 91,
        "isWinner": True,
        "cmPreference": 37,
    },
    {
        "id": "dmk",
        "name": "DMK",
        "fullName": "Dravida Munnetra Kazhagam",
        "color": "#e74c3c",
        "leader": "M.K. Stalin",
        "seats": 68,
        "seatsMin": 60,
        "seatsMax": 76,
        "voteShare": 26.8,
        "change": "▼ –65 seats",
        "changeValue": -65,
        "aiConfidence": 87,
        "isWinner": False,
        "cmPreference": 35,
    },
    {
        "id": "aiadmk",
        "name": "AIADMK",
        "fullName": "All India Anna Dravida Munnetra Kazhagam",
        "color": "#1aaa5c",
        "leader": "Edappadi K. Palaniswami",
        "seats": 34,
        "seatsMin": 28,
        "seatsMax": 40,
        "voteShare": 18.2,
        "change": "▼ –32 seats",
        "changeValue": -32,
        "aiConfidence": 82,
        "isWinner": False,
        "cmPreference": 22,
    },
    {
        "id": "bjp",
        "name": "BJP",
        "fullName": "Bharatiya Janata Party + Alliance",
        "color": "#ff6b1a",
        "leader": "K. Annamalai",
        "seats": 10,
        "seatsMin": 6,
        "seatsMax": 14,
        "voteShare": 14.1,
        "change": "▼ –4 seats",
        "changeValue": -4,
        "aiConfidence": 74,
        "isWinner": False,
        "cmPreference": 6,
    },
    {
        "id": "others",
        "name": "Others",
        "fullName": "Independents & Minor Parties",
        "color": "#8e44ad",
        "leader": "Various",
        "seats": 2,
        "seatsMin": 0,
        "seatsMax": 4,
        "voteShare": 8.5,
        "change": "— –3 seats",
        "changeValue": -3,
        "aiConfidence": 61,
        "isWinner": False,
        "cmPreference": 0,
    },
]

KEY_FACTORS = [
    {
        "id": "anti_incumbency",
        "icon": "🌊",
        "title": "Anti-Incumbency Wave",
        "description": "Five-year DMK incumbency has generated measurable fatigue in 67 of 234 constituencies. Our model quantifies a 14.3% swing advantage for challengers in urban seats.",
        "score": 82,
    },
    {
        "id": "star_power",
        "icon": "⭐",
        "title": "Vijay Star Power",
        "description": "Thalapathy Vijay's mass appeal transcends traditional caste-vote arithmetic. Celebrity entry effect modeled on N.T. Rama Rao (1983) and M.G. Ramachandran precedents.",
        "score": 91,
    },
    {
        "id": "first_time_voters",
        "icon": "👥",
        "title": "First-Time Voter Surge",
        "description": "An estimated 38 lakh new voters aged 18–25 are registered for 2026. AI sentiment analysis of social data indicates 61% lean toward TVK in this cohort.",
        "score": 75,
    },
    {
        "id": "opposition_split",
        "icon": "🤝",
        "title": "Opposition Fragmentation",
        "description": "AIADMK–BJP split fractures the traditional anti-DMK vote pool. Combined AIADMK+BJP vote share (32%) fails to consolidate against TVK's unified challenge.",
        "score": 78,
    },
    {
        "id": "economic_sentiment",
        "icon": "💰",
        "title": "Economic Sentiment",
        "description": "Cost-of-living concerns score 7.2/10 severity in rural belt. Unemployment perception index at 68% — historically correlated with ruling-party seat loss of 40–55 seats.",
        "score": 68,
    },
    {
        "id": "regional_analysis",
        "icon": "🗺️",
        "title": "Regional Constituency Analysis",
        "description": "NLP-processed 234-constituency profiles reveal TVK leading in 120 seats with 55%+ win probability. Strongest in Southern TN (Madurai belt) and Chennai Metro divisions.",
        "score": 88,
    },
]

TICKER_ITEMS = [
    "TVK projected to win 120 seats — MAJORITY SECURED",
    "Vijay leads CM preference poll with 37% approval (Axis-MyIndia)",
    "DMK expected at 68 seats — significant decline from 2021",
    "AIADMK forecast at 34 seats — coalition fragmentation key factor",
    "BJP-Tamil Nadu alliance projects 10 seats amidst Dravidian wave",
    "234-seat Tamil Nadu Legislative Assembly — Majority mark: 118",
    "AI Confidence level at 91.4% — highest model accuracy since 2011",
    "Youth voter surge: 38 lakh first-time voters aged 18–25 registered",
    "Anti-incumbency index: 68% in urban constituencies",
    "Southern TN (Madurai belt) shows strongest TVK swing at +22%",
]

# AI chatbot Q&A knowledge base
QA_DATABASE = {
    "tvk": "TVK (Tamil Vettri Kazhagam) is projected to win 120 seats with a 91% AI confidence level, securing a majority government in Tamil Nadu 2026.",
    "vijay": "Vijay (Thalapathy), leader of TVK, leads the CM preference poll at 37% — the highest of all candidates. His mass appeal spans youth, women, and first-time voters.",
    "dmk": "DMK is projected to win 68 seats — a significant decline of 65 seats from their 2021 tally of 133. Anti-incumbency and Vijay's entry are key factors.",
    "aiadmk": "AIADMK is forecast at 34 seats (range: 28–40), down 32 seats from 2021. The AIADMK-BJP split has fragmented the traditional opposition vote pool.",
    "bjp": "BJP and its alliance partners are projected at 10 seats (range: 6–14). The Dravidian wave limits BJP's expansion in Tamil Nadu.",
    "majority": "The majority mark in Tamil Nadu's 234-seat assembly is 118. TVK is projected at 120 seats — crossing the majority threshold by just 2 seats.",
    "seats": "Total seats in Tamil Nadu Legislative Assembly: 234. Majority mark: 118. TVK: 120, DMK: 68, AIADMK: 34, BJP+: 10, Others: 2.",
    "cm": "CM preference poll results: Vijay (TVK) 37%, M.K. Stalin (DMK) 35%, Edappadi K. Palaniswami (AIADMK) 22%, Others 6%.",
    "stalin": "M.K. Stalin, incumbent CM and DMK leader, polls at 35% CM preference. While his welfare schemes (Kalaignar Magalir Urimai) retain base support, anti-incumbency poses a challenge.",
    "confidence": "The overall AI model confidence for the 2026 prediction is 91.4%, based on 6.2 million data points including swing patterns, CM approval data, and 30 years of electoral history.",
    "anti-incumbency": "Five-year DMK incumbency has generated measurable fatigue in 67 of 234 constituencies. The model quantifies a 14.3% swing advantage for challengers in urban seats.",
    "youth": "An estimated 38 lakh new voters aged 18–25 are registered for 2026. AI sentiment analysis indicates 61% lean toward TVK — a major factor in seat projection.",
    "south": "Southern Tamil Nadu (Madurai belt) shows the strongest TVK swing at +22%. TVK leads with 55%+ win probability in this region.",
    "chennai": "Chennai Metro divisions show significant anti-incumbency fatigue. TVK leads in most urban constituencies with urban voter swing of 14.3% toward challengers.",
    "2021": "In 2021, DMK won 133 seats. The 2026 projection shows DMK at 68 seats — a loss of 65 seats, primarily due to TVK's entry and anti-incumbency.",
    "vote share": "Projected vote shares: TVK 32.4%, DMK 26.8%, AIADMK 18.2%, BJP+Alliance 14.1%, Others 8.5%.",
    "women": "Women voter approval: Vijay (TVK) leads with 41% female voter support. DMK welfare schemes (Magalir Urimai) retain some female base for Stalin.",
}

# ── ROUTES ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Serve the main HTML frontend."""
    return send_from_directory(".", "tamilnadu_election_2026.html")


@app.route("/api/parties", methods=["GET"])
def get_parties():
    """Return all party seat projections and metadata."""
    return jsonify({
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "totalSeats": 234,
        "majorityMark": 118,
        "data": PARTIES,
    })


@app.route("/api/parties/<party_id>", methods=["GET"])
def get_party(party_id):
    """Return data for a single party by ID."""
    party = next((p for p in PARTIES if p["id"] == party_id.lower()), None)
    if not party:
        return jsonify({"status": "error", "message": "Party not found"}), 404
    return jsonify({"status": "ok", "data": party})


@app.route("/api/cm-poll", methods=["GET"])
def get_cm_poll():
    """Return CM preference poll data."""
    poll_data = [
        {
            "candidate": p["leader"],
            "party": p["name"],
            "partyId": p["id"],
            "color": p["color"],
            "percentage": p["cmPreference"],
        }
        for p in PARTIES if p["cmPreference"] > 0
    ]
    poll_data.sort(key=lambda x: x["percentage"], reverse=True)
    return jsonify({
        "status": "ok",
        "source": "Axis-MyIndia Survey · AI-Weighted",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": poll_data,
    })


@app.route("/api/factors", methods=["GET"])
def get_factors():
    """Return key AI prediction factors."""
    return jsonify({
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": KEY_FACTORS,
    })


@app.route("/api/ticker", methods=["GET"])
def get_ticker():
    """Return live ticker news items."""
    return jsonify({
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "items": TICKER_ITEMS,
    })


@app.route("/api/summary", methods=["GET"])
def get_summary():
    """Return overall election summary statistics."""
    return jsonify({
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "totalSeats": 234,
            "majorityMark": 118,
            "aiConfidence": 91.4,
            "dataPoints": "6.2M",
            "modelVersion": "v3.1",
            "lastUpdated": datetime.now(timezone.utc).strftime("%d %b %Y"),
            "predictedWinner": "TVK",
            "predictedWinnerSeats": 120,
            "electionDate": "May 2026",
        },
    })


@app.route("/api/chat", methods=["POST"])
def chat():
    """
    AI Election Chatbot endpoint.
    Accepts { "message": "..." } and returns a context-aware answer.
    """
    data = request.get_json(silent=True)
    if not data or not data.get("message"):
        return jsonify({"status": "error", "message": "No message provided"}), 400

    user_msg = data["message"].lower().strip()

    # Find the best matching answer from our KB
    answer = None
    best_score = 0
    for keyword, response in QA_DATABASE.items():
        if keyword in user_msg:
            score = len(keyword)
            if score > best_score:
                best_score = score
                answer = response

    if not answer:
        # Fallback generic answer
        answer = (
            "Based on our AI model trained on 6.2 million data points, TVK is projected "
            "to win the Tamil Nadu 2026 Assembly Elections with 120 seats — crossing the "
            "118-seat majority mark. Ask me about any specific party, candidate, region, "
            "or election factor for detailed insights!"
        )

    # Simulate short AI thinking delay
    time.sleep(0.3)

    return jsonify({
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "query": data["message"],
        "response": answer,
        "model": "TNElect-AI v3.1",
    })


@app.route("/api/simulate", methods=["GET"])
def simulate_live():
    """
    Returns slightly randomised seat numbers to simulate live model updates.
    Keeps data plausible within realistic swing range.
    """
    simulated = []
    for p in PARTIES:
        swing = random.randint(-3, 3)
        adjusted = max(p["seatsMin"], min(p["seatsMax"], p["seats"] + swing))
        simulated.append({
            "id": p["id"],
            "name": p["name"],
            "seats": adjusted,
            "color": p["color"],
        })

    return jsonify({
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "note": "Live model refresh — data within confidence range",
        "data": simulated,
    })


# ── HEALTH CHECK ─────────────────────────────────────────────────────────────

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "TNElect AI Backend",
        "version": "3.1.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })


# ── MAIN ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"\n{'='*55}")
    print(f"  TNElect AI Backend -- Tamil Nadu 2026")
    print(f"  Running on http://localhost:{port}")
    print(f"  API base: http://localhost:{port}/api/")
    print(f"{'='*55}\n")
    app.run(debug=True, host="0.0.0.0", port=port)
