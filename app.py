import streamlit as st
import time
import sys
import os
import plotly.graph_objects as go

# ── page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="FinAgentX",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Inter:wght@300;400;500;600&display=swap');

  html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #0a0a0f;
    color: #e2e8f0;
  }

  .main-header {
    font-family: 'Space Mono', monospace;
    font-size: 2rem;
    font-weight: 700;
    color: #f8fafc;
    letter-spacing: -0.5px;
    margin-bottom: 0.2rem;
  }

  .sub-header {
    font-size: 0.85rem;
    color: #64748b;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    margin-bottom: 2rem;
  }

  .verdict-box {
    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 1.5rem 2rem;
    margin: 1.5rem 0;
  }

  .verdict-buy  { border-left: 4px solid #22c55e; }
  .verdict-hold { border-left: 4px solid #f59e0b; }
  .verdict-sell { border-left: 4px solid #ef4444; }

  .verdict-label {
    font-family: 'Space Mono', monospace;
    font-size: 2.5rem;
    font-weight: 700;
  }
  .verdict-buy  .verdict-label { color: #22c55e; }
  .verdict-hold .verdict-label { color: #f59e0b; }
  .verdict-sell .verdict-label { color: #ef4444; }

  .confidence-pct {
    font-family: 'Space Mono', monospace;
    font-size: 1rem;
    color: #94a3b8;
    margin-top: 0.3rem;
  }

  .reasoning-text {
    font-size: 0.9rem;
    line-height: 1.6;
    color: #cbd5e1;
    margin-top: 0.8rem;
    border-top: 1px solid #1e293b;
    padding-top: 0.8rem;
  }

  .agent-card {
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.5rem;
    transition: border-color 0.2s;
  }
  .agent-card:hover { border-color: #374151; }

  .agent-name {
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #64748b;
    margin-bottom: 0.3rem;
  }

  .signal-bullish { color: #22c55e; font-weight: 600; font-size: 0.9rem; }
  .signal-bearish { color: #ef4444; font-weight: 600; font-size: 0.9rem; }
  .signal-neutral { color: #f59e0b; font-weight: 600; font-size: 0.9rem; }

  .agent-summary {
    font-size: 0.82rem;
    color: #94a3b8;
    margin-top: 0.2rem;
    line-height: 1.4;
  }

  .conf-bar-bg {
    background: #1e293b;
    border-radius: 4px;
    height: 4px;
    margin-top: 0.5rem;
    overflow: hidden;
  }
  .conf-bar-fill {
    height: 100%;
    border-radius: 4px;
    background: linear-gradient(90deg, #3b82f6, #8b5cf6);
  }

  .ticker-badge {
    display: inline-block;
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 0.2rem 0.7rem;
    font-family: 'Space Mono', monospace;
    font-size: 0.85rem;
    color: #7dd3fc;
    margin-bottom: 1rem;
  }

  .stTextInput > div > div > input {
    background: #1e293b !important;
    border: 1px solid #334155 !important;
    border-radius: 8px !important;
    color: #f8fafc !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 1rem !important;
    padding: 0.6rem 1rem !important;
  }

  .stButton > button {
    background: linear-gradient(135deg, #3b82f6, #6366f1) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 0.85rem !important;
    padding: 0.6rem 1.8rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.5px !important;
    transition: opacity 0.2s !important;
  }
  .stButton > button:hover { opacity: 0.85 !important; }

  div[data-testid="stStatusWidget"] { display: none; }
  footer { visibility: hidden; }
  #MainMenu { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ── header ───────────────────────────────────────────────────────────────────
col_logo, col_title = st.columns([1, 9])
with col_logo:
    st.markdown("### 🧠")
with col_title:
    st.markdown('<div class="main-header">FinAgentX</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Parallel Multi-Agent Stock &amp; Crypto Analyst · Claude Sonnet · LangGraph</div>', unsafe_allow_html=True)

st.divider()

# ── input ─────────────────────────────────────────────────────────────────────
col_input, col_btn, col_examples = st.columns([3, 1, 3])

with col_input:
    ticker_input = st.text_input(
        "Enter Ticker Symbol",
        placeholder="BTC, ETH, AAPL, TSLA, NVDA...",
        label_visibility="collapsed",
    )

with col_btn:
    analyze_btn = st.button("⚡ Analyze", use_container_width=True)

with col_examples:
    st.markdown(
        '<div style="color:#475569;font-size:0.8rem;padding-top:0.6rem;">Examples: BTC · ETH · AAPL · TSLA · NVDA · SOL · MSFT</div>',
        unsafe_allow_html=True
    )

# ── analysis ──────────────────────────────────────────────────────────────────
if analyze_btn and ticker_input.strip():
    raw_input = ticker_input.strip()
    
    if "," in raw_input or " " in raw_input:
        st.error("⚠️ Please enter a single stock ticker only (e.g., NVDA). Multiple tickers are not supported.")
        st.stop()
        
    ticker = raw_input.upper()

    st.markdown(f'<div class="ticker-badge">Analyzing: {ticker}</div>', unsafe_allow_html=True)

    progress_placeholder = st.empty()
    status_placeholder = st.empty()

    with progress_placeholder:
        progress_bar = st.progress(0)

    with status_placeholder:
        st.markdown(
            '<div style="color:#64748b;font-size:0.85rem;font-family:\'Space Mono\',monospace;">⚡ [PARALLEL EXECUTION — all 5 agents firing simultaneously]</div>',
            unsafe_allow_html=True
        )

    try:
        from graph import analyze

        start_time = time.time()

        # Simulate progress while running
        progress_bar.progress(10)
        result = analyze(ticker)
        elapsed = round(time.time() - start_time, 1)

        progress_bar.progress(100)
        time.sleep(0.3)
        progress_placeholder.empty()
        status_placeholder.empty()

        # ── verdict display ───────────────────────────────────────────────────
        verdict = result.get("final_verdict", "HOLD")
        confidence = result.get("final_confidence", 0)
        reasoning = result.get("final_reasoning", "")
        verdict_class = f"verdict-{verdict.lower()}"

        st.markdown(f"""
        <div class="verdict-box {verdict_class}">
          <div class="verdict-label">{verdict}</div>
          <div class="confidence-pct">Confidence: {confidence}% · Execution: {elapsed}s</div>
          <div class="reasoning-text">{reasoning}</div>
        </div>
        """, unsafe_allow_html=True)

        # ── agent breakdown ───────────────────────────────────────────────────
        st.markdown("#### Agent Breakdown")

        signals = result.get("agent_signals", [])
        agent_order = ["price", "sentiment", "onchain", "macro", "risk"]
        signal_map = {s["agent"]: s for s in signals}

        agent_labels = {
            "price": "📈 Price & Technicals",
            "sentiment": "📰 News Sentiment",
            "onchain": "🔗 Market Structure",
            "macro": "🌍 Macro Context",
            "risk": "⚠️ Risk Analysis",
        }

        cols = st.columns(5)
        for i, agent_key in enumerate(agent_order):
            sig = signal_map.get(agent_key)
            if not sig:
                continue
            with cols[i]:
                signal_class = f"signal-{sig['signal'].lower()}"
                conf_pct = int(sig["confidence"] * 100)
                st.markdown(f"""
                <div class="agent-card">
                  <div class="agent-name">{agent_labels.get(agent_key, agent_key)}</div>
                  <div class="{signal_class}">● {sig['signal']}</div>
                  <div class="agent-summary">{sig['summary']}</div>
                  <div class="conf-bar-bg">
                    <div class="conf-bar-fill" style="width:{conf_pct}%"></div>
                  </div>
                  <div style="font-size:0.72rem;color:#475569;margin-top:0.3rem;">Confidence: {conf_pct}%</div>
                </div>
                """, unsafe_allow_html=True)
        # ── data visualizations ────────────────────────────────────────────────
        st.markdown("<br><h4>📊 Data Visualizations</h4>", unsafe_allow_html=True)
        
        viz_col1, viz_col2 = st.columns([1, 1.5])
        
        with viz_col1:
            radar_categories = ["Price", "Sentiment", "On-Chain", "Macro", "Risk"]
            radar_values = []
            for agent_key in ["price", "sentiment", "onchain", "macro", "risk"]:
                sig = signal_map.get(agent_key)
                if sig:
                    val = 1 if sig["signal"] == "BULLISH" else (-1 if sig["signal"] == "BEARISH" else 0)
                    radar_values.append(val * sig["confidence"])
                else:
                    radar_values.append(0)
                    
            radar_values.append(radar_values[0])
            radar_categories_closed = radar_categories + [radar_categories[0]]
            
            fig_radar = go.Figure()
            fig_radar.add_trace(go.Scatterpolar(
                r=radar_values,
                theta=radar_categories_closed,
                fill='toself',
                name='Signal Consensus',
                line_color='#3b82f6',
                fillcolor='rgba(59, 130, 246, 0.3)'
            ))
            fig_radar.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[-1, 1],
                        tickvals=[-1, 0, 1],
                        ticktext=["Bear", "Neutral", "Bull"],
                        gridcolor="#334155",
                        linecolor="#334155"
                    ),
                    angularaxis=dict(gridcolor="#334155", linecolor="#334155")
                ),
                showlegend=False,
                margin=dict(l=40, r=40, t=30, b=30),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#94a3b8", family="Space Mono, monospace"),
                height=350
            )
            st.plotly_chart(fig_radar, use_container_width=True)
            
        with viz_col2:
            price_data = signal_map.get("price", {}).get("raw_data", {})
            macro_data = signal_map.get("macro", {}).get("raw_data", {})
            risk_data = signal_map.get("risk", {}).get("raw_data", {})
            
            rsi_val = price_data.get("rsi", 50)
            fg_val = macro_data.get("fear_greed_value", 50)
            if fg_val == "unavailable" or not isinstance(fg_val, (int, float)): 
                fg_val = 50
                
            vol_val = risk_data.get("annualized_volatility_pct", 0)
            if vol_val == "unavailable" or not isinstance(vol_val, (int, float)):
                vol_val = 0
                
            fig_gauge = go.Figure()
            
            # RSI Gauge
            fig_gauge.add_trace(go.Indicator(
                mode="gauge+number",
                value=rsi_val,
                title={'text': "RSI", 'font': {'size': 14, 'color': '#cbd5e1'}},
                domain={'x': [0, 0.3], 'y': [0.1, 0.9]},
                gauge={
                    'axis': {'range': [0, 100], 'tickcolor': "#334155"},
                    'bar': {'color': "#6366f1"},
                    'bgcolor': "#1e293b",
                    'steps': [
                        {'range': [0, 30], 'color': "rgba(34, 197, 94, 0.2)"},
                        {'range': [70, 100], 'color': "rgba(239, 68, 68, 0.2)"}
                    ]
                }
            ))
            
            # Fear & Greed Gauge
            fig_gauge.add_trace(go.Indicator(
                mode="gauge+number",
                value=fg_val,
                title={'text': "Fear & Greed", 'font': {'size': 14, 'color': '#cbd5e1'}},
                domain={'x': [0.35, 0.65], 'y': [0.1, 0.9]},
                gauge={
                    'axis': {'range': [0, 100], 'tickcolor': "#334155"},
                    'bar': {'color': "#6366f1"},
                    'bgcolor': "#1e293b",
                    'steps': [
                        {'range': [0, 25], 'color': "rgba(34, 197, 94, 0.2)"},
                        {'range': [75, 100], 'color': "rgba(239, 68, 68, 0.2)"}
                    ]
                }
            ))
            
            # Volatility Gauge
            fig_gauge.add_trace(go.Indicator(
                mode="gauge+number",
                value=vol_val,
                number={'suffix': "%"},
                title={'text': "Volatility (Ann)", 'font': {'size': 14, 'color': '#cbd5e1'}},
                domain={'x': [0.7, 1.0], 'y': [0.1, 0.9]},
                gauge={
                    'axis': {'range': [0, max(100, vol_val)], 'tickcolor': "#334155"},
                    'bar': {'color': "#ef4444" if vol_val > 50 else "#6366f1"},
                    'bgcolor': "#1e293b",
                    'steps': [
                        {'range': [50, max(100, vol_val)], 'color': "rgba(239, 68, 68, 0.2)"}
                    ]
                }
            ))
            
            fig_gauge.update_layout(
                margin=dict(l=10, r=10, t=50, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#94a3b8", family="Space Mono, monospace"),
                height=350
            )
            st.plotly_chart(fig_gauge, use_container_width=True)

        with st.expander("💡 Click here to understand what these visuals are saying"):
            st.markdown("""
            **Radar Chart (The Web):** 
            - **Wide Shape**: The market strongly agrees it's time to **BUY**.
            - **Tiny Shape**: The agents see extreme danger; time to **SELL**.

            **RSI (Price Momentum):**
            - **Green Zone (<30)**: The asset crashed too fast. Sellers are exhausted. **Bullish bounce expected.**
            - **Red Zone (>70)**: The asset pumped too fast. Buyers are greedy. **Bearish crash expected.**

            **Fear & Greed (Market Emotion):**
            - **Green Zone (<25)**: Pure panic and terror. **Buy the fear.**
            - **Red Zone (>75)**: Euphoria and greed. **Sell the top.**

            **Volatility (Risk Level):**
            - **Blue (<50%)**: Normal, predictable swings. **Manageable risk.**
            - **Red (>50%)**: Violent, extreme turbulence. **Very high risk of wipeout.**
            """)

        # ── raw data expander ──────────────────────────────────────────────────
        with st.expander("🔍 Raw Agent Data"):
            import json
            for sig in signals:
                st.markdown(f"**{sig['agent'].upper()}** — {sig['signal']} ({int(sig['confidence']*100)}%)")
                if sig.get("raw_data"):
                    st.json(sig["raw_data"])
                st.markdown("---")

        st.markdown(
            f'<div style="color:#334155;font-size:0.75rem;text-align:right;margin-top:1rem;">⚡ Completed in {elapsed}s · Sequential would take ~{elapsed*5:.0f}s · {ticker} · {result.get("asset_type","").upper()}</div>',
            unsafe_allow_html=True
        )

    except Exception as e:
        progress_placeholder.empty()
        status_placeholder.empty()
        st.error(f"Analysis failed: {str(e)}")
        st.info("Make sure your .env file has GROQ_API_KEY, NEWS_API_KEY, and FRED_API_KEY set.")

elif analyze_btn:
    st.warning("Please enter a ticker symbol.")

else:
    # Empty state
    st.markdown("""
    <div style="
      text-align: center;
      padding: 4rem 2rem;
      color: #334155;
    ">
      <div style="font-size: 3rem; margin-bottom: 1rem;">🧠</div>
      <div style="font-family: 'Space Mono', monospace; font-size: 1.1rem; color: #475569; margin-bottom: 0.5rem;">
        Five AI agents. One verdict.
      </div>
      <div style="font-size: 0.85rem; color: #334155; max-width: 400px; margin: 0 auto; line-height: 1.7;">
        Price · Sentiment · On-Chain · Macro · Risk<br>
        All running in parallel via LangGraph fan-out.<br>
        Enter any stock or crypto ticker above to begin.
      </div>
    </div>
    """, unsafe_allow_html=True)
