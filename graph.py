from langgraph.graph import StateGraph, END
from state import FinAgentXState
from agents.price_agent import price_agent
from agents.sentiment_agent import sentiment_agent
from agents.onchain_agent import onchain_agent
from agents.macro_agent import macro_agent
from agents.risk_agent import risk_agent
from agents.synthesis_agent import synthesis_agent


def orchestrator(state: FinAgentXState) -> dict:
    """Validate and normalize the ticker symbol."""
    ticker = state["ticker"].upper().strip()

    # Detect asset type based on known crypto tickers
    crypto_tickers = {
        "BTC", "ETH", "SOL", "BNB", "DOGE", "ADA", "AVAX",
        "DOT", "MATIC", "LINK", "XRP", "LTC", "UNI", "ATOM",
        "FIL", "APT", "ARB", "OP", "INJ", "SUI", "SEI",
    }

    asset_type = "crypto" if ticker in crypto_tickers else "stock"

    return {
        "ticker": ticker,
        "asset_type": asset_type,
        "agent_signals": [],
        "final_verdict": None,
        "final_confidence": None,
        "final_reasoning": None,
    }


def build_graph() -> StateGraph:
    """Build the parallel fan-out LangGraph."""
    builder = StateGraph(FinAgentXState)

    # Add all nodes
    builder.add_node("orchestrator", orchestrator)
    builder.add_node("price_agent", price_agent)
    builder.add_node("sentiment_agent", sentiment_agent)
    builder.add_node("onchain_agent", onchain_agent)
    builder.add_node("macro_agent", macro_agent)
    builder.add_node("risk_agent", risk_agent)
    builder.add_node("synthesis_agent", synthesis_agent)

    # Orchestrator fans out to all 5 agents simultaneously
    builder.set_entry_point("orchestrator")
    builder.add_edge("orchestrator", "price_agent")
    builder.add_edge("orchestrator", "sentiment_agent")
    builder.add_edge("orchestrator", "onchain_agent")
    builder.add_edge("orchestrator", "macro_agent")
    builder.add_edge("orchestrator", "risk_agent")

    # All 5 agents fan in to synthesis
    builder.add_edge("price_agent", "synthesis_agent")
    builder.add_edge("sentiment_agent", "synthesis_agent")
    builder.add_edge("onchain_agent", "synthesis_agent")
    builder.add_edge("macro_agent", "synthesis_agent")
    builder.add_edge("risk_agent", "synthesis_agent")

    builder.add_edge("synthesis_agent", END)

    return builder.compile()


# Compile once at import time
graph = build_graph()


def analyze(ticker: str) -> FinAgentXState:
    """Run the full analysis pipeline for a ticker."""
    initial_state = {
        "ticker": ticker,
        "asset_type": "stock",  # orchestrator will detect
        "agent_signals": [],
        "final_verdict": None,
        "final_confidence": None,
        "final_reasoning": None,
    }
    return graph.invoke(initial_state)
