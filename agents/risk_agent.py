import yfinance as yf
import pandas as pd
import numpy as np
from agents import llm, safe_parse_json
from state import FinAgentXState, AgentSignal


def risk_agent(state: FinAgentXState) -> dict:
    ticker = state["ticker"]
    yfin_ticker = f"{ticker}-USD" if state["asset_type"] == "crypto" else ticker

    try:
        data = yf.download(yfin_ticker, period="90d", interval="1d", progress=False)

        if data.empty:
            return {"agent_signals": [AgentSignal(
                agent="risk", signal="NEUTRAL", confidence=0.0,
                summary=f"No data for risk analysis of {ticker}", raw_data={}
            )]}

        close = data["Close"].squeeze()
        returns = close.pct_change().dropna()

        # Annualized volatility
        ann_vol = round(float(returns.std() * np.sqrt(252)) * 100, 2)

        # Max drawdown over the period
        rolling_max = close.cummax()
        drawdown = (close - rolling_max) / rolling_max
        max_drawdown = round(float(drawdown.min()) * 100, 2)

        # Sharpe ratio (annualized, assuming 5% risk-free rate)
        risk_free_daily = 0.05 / 252
        excess_returns = returns - risk_free_daily
        sharpe = round(float(excess_returns.mean() / excess_returns.std() * np.sqrt(252)), 3) if excess_returns.std() > 0 else 0

        # VIX proxy — try to fetch actual VIX
        vix_value = "unavailable"
        try:
            vix = yf.download("^VIX", period="5d", interval="1d", progress=False)
            if not vix.empty:
                vix_value = round(float(vix["Close"].iloc[-1]), 2)
        except Exception:
            pass

        raw_data = {
            "annualized_volatility_pct": ann_vol,
            "max_drawdown_90d_pct": max_drawdown,
            "sharpe_ratio_90d": sharpe,
            "vix": vix_value,
            "daily_returns_std_pct": round(float(returns.std()) * 100, 3),
        }

        prompt = f"""You are a risk analyst. Assess the risk profile for {ticker}:

Annualized volatility: {ann_vol}%
Max drawdown (90 days): {max_drawdown}%
Sharpe ratio: {sharpe}
VIX: {vix_value}
Daily return std dev: {raw_data['daily_returns_std_pct']}%

Risk interpretation:
- Volatility >50% = high risk (especially for crypto)
- Max drawdown < -30% = severe risk
- Sharpe < 0 = risk not compensated
- VIX > 25 = elevated market fear

Return ONLY valid JSON with exactly these fields, no other text:
{{"signal": "BULLISH" or "BEARISH" or "NEUTRAL", "confidence": 0.0 to 1.0, "summary": "one sentence under 20 words"}}

Note: BULLISH = risk looks manageable, BEARISH = high risk environment, NEUTRAL = moderate risk."""

        result_raw = llm.invoke(prompt)
        result = safe_parse_json(result_raw.content)

        return {"agent_signals": [AgentSignal(
            agent="risk",
            signal=result["signal"],
            confidence=float(result["confidence"]),
            summary=result["summary"],
            raw_data=raw_data
        )]}

    except Exception as e:
        return {"agent_signals": [AgentSignal(
            agent="risk", signal="NEUTRAL", confidence=0.0,
            summary=f"Risk agent error: {str(e)[:60]}", raw_data={}
        )]}
