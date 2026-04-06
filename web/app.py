"""Streamlit web interface for the Infoway AI Investment Advisor."""

from __future__ import annotations

import sys
import os

# Ensure the project root is on sys.path so ``advisor`` is importable.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from advisor.agent import InvestmentAdvisor
from advisor.report import format_report
from datetime import datetime, timezone


# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Infoway AI Investment Advisor",
    page_icon="📈",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Sidebar — API keys
# ---------------------------------------------------------------------------

with st.sidebar:
    st.title("Settings")

    anthropic_key = st.text_input(
        "Anthropic API Key",
        value=os.environ.get("ANTHROPIC_API_KEY", ""),
        type="password",
        help="Required. Get yours at https://console.anthropic.com",
    )
    infoway_key = st.text_input(
        "Infoway API Key",
        value=os.environ.get("INFOWAY_API_KEY", ""),
        type="password",
        help="Required. Get yours at https://infoway.io",
    )

    st.divider()
    st.markdown(
        "**Quick Start**\n\n"
        "1. Enter your API keys above\n"
        "2. Type a question or use a preset\n"
        "3. Wait for the AI to fetch data and analyze\n"
    )
    st.divider()
    st.caption(
        "Powered by [Claude](https://anthropic.com) "
        "and [Infoway](https://infoway.io)"
    )

# ---------------------------------------------------------------------------
# Main area
# ---------------------------------------------------------------------------

st.title("Infoway AI Investment Advisor")
st.markdown(
    "Ask any question about stocks, markets, or sectors. "
    "The AI advisor will fetch real-time data and provide expert analysis."
)

# --- Preset buttons ---
st.subheader("Presets")
col1, col2, col3 = st.columns(3)

with col1:
    btn_briefing = st.button("Daily Briefing", use_container_width=True)
with col2:
    btn_diagnosis = st.button("Stock Diagnosis", use_container_width=True)
with col3:
    btn_rotation = st.button("Sector Rotation", use_container_width=True)

# Preset inputs (shown conditionally)
preset_query: str | None = None
preset_title: str | None = None

if btn_briefing:
    preset_query = (
        "Give me a comprehensive daily market briefing for today. Cover:\n"
        "1. Overall market sentiment and temperature for HK and US markets\n"
        "2. Market breadth (advancers vs decliners) for both markets\n"
        "3. Top-performing and worst-performing sectors in each market\n"
        "4. Key takeaways and what investors should watch for today"
    )
    preset_title = "Daily Market Briefing"

if btn_diagnosis:
    symbol = st.session_state.get("diag_symbol", "AAPL.US")
    preset_query = (
        f"Perform a comprehensive investment diagnosis for {symbol}. "
        "Analyze: current price action, company overview, valuation metrics, "
        "analyst ratings, panoramic overview, and key price drivers. "
        "Conclude with an overall assessment."
    )
    preset_title = f"Stock Diagnosis: {symbol}"

if btn_rotation:
    market = st.session_state.get("rotation_market", "US")
    preset_query = (
        f"Analyze sector rotation patterns in the {market} market. "
        "Identify top 5 outperforming and bottom 5 underperforming sectors. "
        "Analyze what the rotation pattern tells us about the current market cycle. "
        "Suggest which sectors may continue to lead."
    )
    preset_title = f"Sector Rotation: {market}"

# Extra inputs for presets
with st.expander("Preset Parameters"):
    diag_symbol = st.text_input(
        "Stock symbol (for diagnosis)",
        value="AAPL.US",
        key="diag_symbol",
    )
    rotation_market = st.selectbox(
        "Market (for rotation)",
        options=["US", "HK", "CN", "SG"],
        key="rotation_market",
    )

st.divider()

# --- Free-form query ---
query = st.text_area(
    "Or ask your own question:",
    placeholder="e.g. Compare the valuations of AAPL.US and MSFT.US",
    height=100,
)
btn_ask = st.button("Analyze", type="primary", use_container_width=True)

# ---------------------------------------------------------------------------
# Execution
# ---------------------------------------------------------------------------

final_query = None
report_title = "Analysis"

if btn_ask and query.strip():
    final_query = query.strip()
    report_title = "Custom Analysis"
elif preset_query:
    final_query = preset_query
    report_title = preset_title or "Analysis"

if final_query:
    if not anthropic_key or not infoway_key:
        st.error("Please enter both API keys in the sidebar to continue.")
    else:
        with st.spinner("Fetching data and analyzing... this may take a moment."):
            try:
                advisor = InvestmentAdvisor(
                    anthropic_api_key=anthropic_key,
                    infoway_api_key=infoway_key,
                )
                raw_response = advisor.analyze(final_query)
                advisor.close()

                report = format_report(
                    title=report_title,
                    content=raw_response,
                    timestamp=datetime.now(timezone.utc),
                )

                st.divider()
                st.markdown(report)

            except Exception as exc:
                st.error(f"An error occurred: {exc}")
