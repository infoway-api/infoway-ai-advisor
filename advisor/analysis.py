"""Pre-built analysis templates for common investment research tasks."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from advisor.agent import InvestmentAdvisor


def daily_briefing(advisor: InvestmentAdvisor) -> str:
    """Generate a daily market briefing covering HK and US markets.

    Fetches market temperature, breadth, and leading sectors to produce
    a concise morning overview.
    """
    query = (
        "Give me a comprehensive daily market briefing for today. Cover:\n"
        "1. Overall market sentiment and temperature for HK and US markets\n"
        "2. Market breadth (advancers vs decliners) for both markets\n"
        "3. Top-performing and worst-performing sectors in each market\n"
        "4. Key takeaways and what investors should watch for today\n\n"
        "Use real-time data to support every point."
    )
    return advisor.analyze(query)


def stock_diagnosis(advisor: InvestmentAdvisor, symbol: str) -> str:
    """Run a comprehensive single-stock analysis.

    Examines price action, valuation, analyst ratings, company overview,
    and key drivers.

    Args:
        symbol: Stock symbol, e.g. ``'AAPL.US'`` or ``'700.HK'``.
    """
    query = (
        f"Perform a comprehensive investment diagnosis for {symbol}. "
        "Please analyze:\n"
        "1. Current price action and trading data\n"
        "2. Company overview and business profile\n"
        "3. Valuation metrics (P/E, P/B, market cap, dividend yield, etc.)\n"
        "4. Analyst ratings and consensus target price\n"
        "5. Panoramic financial overview\n"
        "6. Key price drivers and catalysts\n\n"
        "Conclude with an overall assessment: is the stock attractive at "
        "current levels? What are the key risks and opportunities?"
    )
    return advisor.analyze(query)


def sector_rotation(advisor: InvestmentAdvisor, market: str = "US") -> str:
    """Analyze sector rotation patterns for a given market.

    Examines which sectors are leading and lagging to identify rotation
    trends.

    Args:
        market: Market code, e.g. ``'US'``, ``'HK'``, or ``'CN'``.
    """
    query = (
        f"Analyze sector rotation patterns in the {market} market. "
        "Please:\n"
        "1. Get the full industry sector list with performance data\n"
        "2. Identify the top 5 outperforming sectors and bottom 5 "
        "underperforming sectors\n"
        "3. Analyze what the rotation pattern tells us about the current "
        "market cycle (risk-on vs risk-off, growth vs value, etc.)\n"
        "4. Highlight any notable sector divergences\n"
        "5. Suggest which sectors may continue to lead and which may "
        "be poised for a reversal\n\n"
        "Use real-time sector data to support your analysis."
    )
    return advisor.analyze(query)
