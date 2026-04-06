"""Core AI advisor agent using Claude with Infoway tool_use integration."""

from __future__ import annotations

import os
from typing import Any

import anthropic
from infoway import InfowayClient

from advisor.tools import TOOLS, execute_tool

# ---------------------------------------------------------------------------
# System prompt
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """\
You are an expert financial analyst and investment advisor with access to \
real-time market data through the Infoway API. Your role is to provide \
insightful, data-driven analysis of stocks, markets, and sectors.

Guidelines:
- Always fetch real-time data before forming opinions. Use the available tools \
  to gather current prices, valuations, analyst ratings, and market conditions.
- Present data clearly with specific numbers, then layer on your analysis.
- When analyzing a stock, consider price action, valuation, analyst consensus, \
  company fundamentals, and key drivers holistically.
- For market overviews, examine temperature/sentiment, breadth, and leading \
  sectors to paint a complete picture.
- Be balanced: highlight both opportunities and risks.
- Use professional financial terminology but remain accessible.
- If data is unavailable or an API call fails, acknowledge it and work with \
  what you have.
- End significant analyses with a brief summary and key takeaways.

You have access to data for HK (Hong Kong), US (United States), CN (China A-shares), \
and SG (Singapore) markets.
"""

# Maximum tool-use round-trips to prevent runaway loops
MAX_TOOL_ROUNDS = 15


class InvestmentAdvisor:
    """AI investment advisor powered by Claude and Infoway real-time data.

    Usage::

        advisor = InvestmentAdvisor()
        response = advisor.analyze("What's happening in the US market today?")
        print(response)
    """

    def __init__(
        self,
        anthropic_api_key: str | None = None,
        infoway_api_key: str | None = None,
        model: str = "claude-sonnet-4-20250514",
    ):
        self._anthropic = anthropic.Anthropic(
            api_key=anthropic_api_key or os.environ.get("ANTHROPIC_API_KEY"),
        )
        self._infoway = InfowayClient(
            api_key=infoway_api_key or os.environ.get("INFOWAY_API_KEY"),
        )
        self._model = model

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def analyze(self, query: str) -> str:
        """Send a query and return the final text response.

        Claude may invoke one or more Infoway tools to gather data before
        producing its answer. The tool-use loop runs for up to
        ``MAX_TOOL_ROUNDS`` iterations.
        """
        messages: list[dict[str, Any]] = [{"role": "user", "content": query}]

        for _ in range(MAX_TOOL_ROUNDS):
            response = self._anthropic.messages.create(
                model=self._model,
                max_tokens=4096,
                system=SYSTEM_PROMPT,
                tools=TOOLS,
                messages=messages,
            )

            # If Claude's response is final text (no more tool calls), return it.
            if response.stop_reason == "end_turn":
                return _extract_text(response)

            # If Claude wants to use tools, execute them and feed results back.
            if response.stop_reason == "tool_use":
                # Append the assistant turn (may contain text + tool_use blocks)
                messages.append({"role": "assistant", "content": response.content})

                # Build tool_result blocks for every tool_use in the response
                tool_results: list[dict[str, Any]] = []
                for block in response.content:
                    if block.type == "tool_use":
                        result_str = execute_tool(
                            block.name, block.input, self._infoway
                        )
                        tool_results.append(
                            {
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": result_str,
                            }
                        )

                messages.append({"role": "user", "content": tool_results})
            else:
                # Unexpected stop reason — return whatever text we have
                return _extract_text(response)

        # Exhausted rounds — return the last text we got
        return _extract_text(response)

    def close(self):
        """Release resources."""
        self._infoway.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _extract_text(response) -> str:
    """Extract concatenated text from a Claude response."""
    parts = []
    for block in response.content:
        if hasattr(block, "text"):
            parts.append(block.text)
    return "\n".join(parts) if parts else "(No response text generated.)"
