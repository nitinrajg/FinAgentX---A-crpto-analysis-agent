# 🧠 FinAgentX — Parallel Multi-Agent Stock & Crypto Analyst

Five AI agents fire **simultaneously in parallel**, each analyzing a different dimension of any stock or crypto ticker. A sixth agent synthesizes all signals into a final **BUY / HOLD / SELL** verdict with a confidence score.

Built with LangGraph's parallel fan-out architecture — the same pattern used by production AI systems.

## Architecture

```mermaid
graph TD
    User([User Input: Ticker]) --> Orchestrator[Orchestrator Node]
    
    subgraph Parallel_Analysis [Parallel Multi-Agent Analysis]
        direction LR
        Orchestrator --> Price[Price Agent]
        Orchestrator --> Sentiment[Sentiment Agent]
        Orchestrator --> OnChain[On-Chain Agent]
        Orchestrator --> Macro[Macro Agent]
        Orchestrator --> Risk[Risk Agent]
    end

    Price --> Synthesis[Synthesis Agent]
    Sentiment --> Synthesis
    OnChain --> Synthesis
    Macro --> Synthesis
    Risk --> Synthesis

    Synthesis --> Verdict{Final Verdict}
    Verdict --> Buy[BUY]
    Verdict --> Hold[HOLD]
    Verdict --> Sell[SELL]
    
    style Parallel_Analysis fill:#1e293b,stroke:#334155,color:#f8fafc
    style User fill:#3b82f6,color:#fff
    style Synthesis fill:#8b5cf6,color:#fff
    style Verdict fill:#f59e0b,color:#fff
```

| Agent | Data Source | What It Analyzes |
|-------|------------|-----------------|
| **Price** | yfinance | RSI, MACD, Bollinger Bands, 7-day trend |
| **Sentiment** | NewsAPI | Last 3 days of headlines, sentiment score |
| **On-Chain** | CoinGecko / yfinance | Market cap rank, volume ratios, momentum |
| **Macro** | FRED API | DXY, Fed funds rate, yield curve, Fear & Greed |
| **Risk** | yfinance | Annualized volatility, max drawdown, VIX, Sharpe |

**Performance**: ~4s parallel vs ~20s sequential (5x faster)

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
# or with uv:
uv add -r requirements.txt
```

### 2. Get free API keys

- **Groq** → [console.groq.com](https://console.groq.com) — email signup, no credit card, 300-500 tokens/sec
- **NewsAPI** → [newsapi.org](https://newsapi.org) — 100 req/day free
- **FRED API** → [fred.stlouisfed.org/docs/api/api_key.html](https://fred.stlouisfed.org/docs/api/api_key.html) — completely free
- **CoinGecko** — no key needed

### 3. Create your `.env` file

```bash
cp .env.example .env
# Edit .env with your real keys
```

### 4. Run the Streamlit dashboard

```bash
streamlit run app.py
```

### 5. Or run from the command line

```python
from graph import analyze

result = analyze("BTC")
print(f"Verdict: {result['final_verdict']} ({result['final_confidence']}%)")
print(f"Reasoning: {result['final_reasoning']}")
```

## Project Structure

```
finagentx/
├── .env                    # your API keys (never commit this)
├── .env.example            # template
├── requirements.txt
├── state.py                # shared TypedDict state
├── graph.py                # LangGraph wiring (parallel fan-out)
├── app.py                  # Streamlit dashboard
└── agents/
    ├── __init__.py         # shared Groq LLM client + safe_parse_json
    ├── price_agent.py      # RSI, MACD, Bollinger Bands
    ├── sentiment_agent.py  # NewsAPI + LLM sentiment scoring
    ├── onchain_agent.py    # CoinGecko / yfinance market structure
    ├── macro_agent.py      # FRED API + Fear & Greed index
    ├── risk_agent.py       # Volatility, drawdown, Sharpe, VIX
    └── synthesis_agent.py  # Weighted signal merge → final verdict
```

## Common Issues

| Problem | Fix |
|---------|-----|
| `GROQ_API_KEY not found` | Check your `.env` file exists and has the key |
| `newsapi` 426 error | Free tier limit hit; wait or upgrade |
| yfinance returns empty | Ticker may be delisted or wrong format |
| CoinGecko 429 | Rate limited; add `time.sleep(1)` before the API call |
| `langgraph` import error | Run `pip install langgraph>=0.3.0` |

## Tech Stack

- **Python 3.12+**
- **LangGraph 0.3+** — parallel agent orchestration
- **Groq** — llama-3.3-70b-versatile (free, 128K context, GPT-4o quality)
- **Streamlit** — dashboard UI
- All data APIs are **free tier**

---
*Based on the tutorial by [@datasciencebrain](https://www.instagram.com/datasciencebrain)*
