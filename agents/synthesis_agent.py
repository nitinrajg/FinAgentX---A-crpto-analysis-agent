import json
from agents import llm, safe_parse_json
from state import FinAgentXState, AgentSignal


# Agent weights — risk and macro override bullish signals
AGENT_WEIGHTS = {
    "price": 0.25,
    "sentiment": 0.20,
    "onchain": 0.20,
    "macro": 0.20,
    "risk": 0.15,
}


def synthesis_agent(state: FinAgentXState) -> dict:
    ticker = state["ticker"]
    signals = state["agent_signals"]

    # Build signal summary for the LLM
    signal_summary = []
    for s in signals:
        signal_summary.append({
            "agent": s["agent"],
            "signal": s["signal"],
            "confidence": s["confidence"],
            "summary": s["summary"],
            "weight": AGENT_WEIGHTS.get(s["agent"], 0.2),
        })

    # Calculate weighted score for context
    score = 0.0
    total_weight = 0.0
    for s in signal_summary:
        w = s["weight"]
        val = 1 if s["signal"] == "BULLISH" else (-1 if s["signal"] == "BEARISH" else 0)
        score += val * w * s["confidence"]
        total_weight += w

    weighted_score = round(score / total_weight if total_weight > 0 else 0, 3)

    prompt = f"""You are a senior portfolio analyst making a final investment decision for {ticker}.

You have received signals from 5 specialist agents:

{json.dumps(signal_summary, indent=2)}

Weighted signal score: {weighted_score} (range: -1.0 bearish to +1.0 bullish)

Agent weights: Price=25%, Sentiment=20%, On-Chain=20%, Macro=20%, Risk=15%

Make the final verdict considering:
1. The weighted balance of signals
2. If RISK agent is BEARISH with high confidence, be cautious regardless of other signals
3. If MACRO is BEARISH, that headwind affects all assets
4. Strong agreement across agents = higher confidence
5. Mixed signals = lean toward HOLD with lower confidence

Return ONLY valid JSON with exactly these fields, no other text:
{{"verdict": "BUY" or "HOLD" or "SELL", "confidence": 0 to 100 (as integer percentage), "reasoning": "2-3 sentences explaining the key factors"}}"""

    try:
        result_raw = llm.invoke(prompt)
        result = safe_parse_json(result_raw.content)

        confidence = result["confidence"]
        if isinstance(confidence, float) and confidence <= 1.0:
            confidence = int(confidence * 100)
        else:
            confidence = int(confidence)

        return {
            "final_verdict": result["verdict"],
            "final_confidence": confidence,
            "final_reasoning": result["reasoning"],
        }

    except Exception as e:
        return {
            "final_verdict": "HOLD",
            "final_confidence": 0,
            "final_reasoning": f"Synthesis error: {str(e)[:100]}",
        }
