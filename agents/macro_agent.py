import os
import json
import requests
from agents import llm, safe_parse_json
from state import FinAgentXState, AgentSignal


def fetch_fred(series_id: str, api_key: str, limit: int = 5) -> list:
    """Fetch recent values from a FRED economic data series."""
    url = "https://api.stlouisfed.org/fred/series/observations"
    params = {
        "series_id": series_id, "api_key": api_key,
        "file_type": "json", "sort_order": "desc", "limit": limit,
    }
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    # FRED uses "." as placeholder for missing/unreleased data — filter those out
    return [
        {"date": o["date"], "value": round(float(o["value"]), 4)}
        for o in resp.json().get("observations", [])
        if o["value"] != "."
    ]


def macro_agent(state: FinAgentXState) -> dict:
    ticker = state["ticker"]

    try:
        fred_key = os.getenv("FRED_API_KEY")

        raw_data = {}

        # DXY proxy: Trade Weighted USD Index
        try:
            dxy = fetch_fred("DTWEXBGS", fred_key, limit=3)
            raw_data["dxy_recent"] = dxy[:2]
            raw_data["dxy_trend"] = "rising" if len(dxy) >= 2 and dxy[0]["value"] > dxy[1]["value"] else "falling"
        except Exception:
            raw_data["dxy_recent"] = "unavailable"

        # Federal funds rate
        try:
            fed_rate = fetch_fred("FEDFUNDS", fred_key, limit=3)
            raw_data["fed_funds_rate"] = fed_rate[0]["value"] if fed_rate else "unavailable"
        except Exception:
            raw_data["fed_funds_rate"] = "unavailable"

        # 10Y-2Y yield spread (recession indicator)
        try:
            yield_spread = fetch_fred("T10Y2Y", fred_key, limit=2)
            raw_data["yield_curve_spread_10y2y"] = yield_spread[0]["value"] if yield_spread else "unavailable"
        except Exception:
            raw_data["yield_curve_spread_10y2y"] = "unavailable"

        # Fear & Greed Index (crypto/market sentiment)
        try:
            fg_resp = requests.get("https://api.alternative.me/fng/?limit=1", timeout=5)
            fg_data = fg_resp.json()
            fg = fg_data["data"][0]
            raw_data["fear_greed_value"] = int(fg["value"])
            raw_data["fear_greed_label"] = fg["value_classification"]
        except Exception:
            raw_data["fear_greed_value"] = "unavailable"

        prompt = f"""You are a macro economist. Analyze these macro conditions for their impact on {ticker}:

{json.dumps(raw_data, indent=2)}

Key interpretations:
- Rising DXY = bearish for risk assets (crypto/growth stocks)
- Inverted yield curve (negative spread) = recession risk = bearish
- High fear & greed (>75) = market overheated = caution
- Low fear & greed (<25) = extreme fear = potential buying opportunity

Return ONLY valid JSON with exactly these fields, no other text:
{{"signal": "BULLISH" or "BEARISH" or "NEUTRAL", "confidence": 0.0 to 1.0, "summary": "one sentence under 20 words"}}"""

        result_raw = llm.invoke(prompt)
        result = safe_parse_json(result_raw.content)

        return {"agent_signals": [AgentSignal(
            agent="macro",
            signal=result["signal"],
            confidence=float(result["confidence"]),
            summary=result["summary"],
            raw_data=raw_data
        )]}

    except Exception as e:
        return {"agent_signals": [AgentSignal(
            agent="macro", signal="NEUTRAL", confidence=0.0,
            summary=f"Macro agent error: {str(e)[:60]}", raw_data={}
        )]}
