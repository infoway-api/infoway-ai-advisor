"""Claude tool_use tool definitions wrapping the Infoway SDK.

Each tool has a name, description, and input_schema suitable for the
Anthropic messages API ``tools`` parameter.  ``execute_tool`` dispatches
a tool call to the correct SDK method.
"""

from __future__ import annotations

import json
from typing import Any

from infoway import InfowayClient

# ---------------------------------------------------------------------------
# Tool definitions (Claude tool_use format)
# ---------------------------------------------------------------------------

TOOLS: list[dict[str, Any]] = [
    {
        "name": "get_stock_trade",
        "description": (
            "Get real-time trade data for stocks including latest price, volume, "
            "change percentage, and timestamp. Supports HK, US, and CN equities. "
            "Example codes: 'AAPL.US', '700.HK', '600519.SH'."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "codes": {
                    "type": "string",
                    "description": (
                        "Comma-separated stock symbol codes. "
                        "Examples: 'AAPL.US' for Apple, '700.HK' for Tencent, "
                        "'AAPL.US,MSFT.US,GOOGL.US' for multiple US stocks."
                    ),
                },
            },
            "required": ["codes"],
        },
    },
    {
        "name": "get_market_temperature",
        "description": (
            "Get market temperature / sentiment overview for specified markets. "
            "Shows overall market heat, advance-decline ratios, and sentiment indicators. "
            "Useful for gauging whether the market is bullish, bearish, or neutral."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "market": {
                    "type": "string",
                    "description": (
                        "Comma-separated market codes. Available: HK, US, CN, SG. "
                        "Example: 'HK,US' for Hong Kong and US markets. "
                        "Defaults to all markets if omitted."
                    ),
                    "default": "HK,US,CN,SG",
                },
            },
        },
    },
    {
        "name": "get_market_breadth",
        "description": (
            "Get market breadth data showing advance/decline statistics for a single market. "
            "Includes the number of advancing, declining, and unchanged stocks. "
            "Useful for assessing the overall health and participation in a rally or decline."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "market": {
                    "type": "string",
                    "description": "Market code: 'HK', 'US', 'CN', or 'SG'.",
                },
            },
            "required": ["market"],
        },
    },
    {
        "name": "get_industry_list",
        "description": (
            "Get the full list of industry sectors for a market with performance data. "
            "Includes change percentage, member count, and leading stocks in each sector. "
            "Useful for sector rotation analysis and finding hot industries."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "market": {
                    "type": "string",
                    "description": "Market code: 'HK', 'US', or 'CN'.",
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of industries to return.",
                    "default": 200,
                },
            },
            "required": ["market"],
        },
    },
    {
        "name": "get_company_overview",
        "description": (
            "Get company profile and overview for a stock. Includes business description, "
            "CEO, employee count, founding date, headquarters, and key financial metrics."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "Stock symbol, e.g. 'AAPL.US', '700.HK', '600519.SH'.",
                },
            },
            "required": ["symbol"],
        },
    },
    {
        "name": "get_stock_valuation",
        "description": (
            "Get stock valuation metrics including P/E ratio, P/B ratio, market cap, "
            "EV/EBITDA, dividend yield, and other fundamental valuation ratios. "
            "Essential for assessing whether a stock is overvalued or undervalued."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "Stock symbol, e.g. 'AAPL.US', '700.HK'.",
                },
            },
            "required": ["symbol"],
        },
    },
    {
        "name": "get_stock_ratings",
        "description": (
            "Get analyst ratings and consensus for a stock. "
            "Includes buy/sell/hold counts, average target price, and rating distribution. "
            "Provides Wall Street consensus view on the stock."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "Stock symbol, e.g. 'AAPL.US', '700.HK'.",
                },
            },
            "required": ["symbol"],
        },
    },
    {
        "name": "get_stock_panorama",
        "description": (
            "Get a panoramic summary of a stock including key financial data, "
            "performance metrics, and a comprehensive stock overview. "
            "Good starting point for a quick holistic view of any stock."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "Stock symbol, e.g. 'AAPL.US', '700.HK'.",
                },
            },
            "required": ["symbol"],
        },
    },
    {
        "name": "get_stock_drivers",
        "description": (
            "Get the key price drivers and catalysts for a stock. "
            "Shows the factors currently influencing the stock's price movement, "
            "such as earnings, news, sector trends, and macro events."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "Stock symbol, e.g. 'AAPL.US', '700.HK'.",
                },
            },
            "required": ["symbol"],
        },
    },
    {
        "name": "search_symbols",
        "description": (
            "Search and list available trading symbols. "
            "Returns symbols with their names, market, and type information. "
            "Useful when you need to find the correct symbol code for a company or asset."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "market": {
                    "type": "string",
                    "description": (
                        "Filter by market code: 'HK', 'US', 'CN', 'SG', 'JP', 'IN'. "
                        "Leave empty to list all markets."
                    ),
                },
            },
        },
    },
]


# ---------------------------------------------------------------------------
# Tool execution dispatcher
# ---------------------------------------------------------------------------


def execute_tool(name: str, args: dict[str, Any], infoway_client: InfowayClient) -> str:
    """Execute a tool call and return the JSON-serialized result.

    Args:
        name: Tool name matching one of the TOOLS definitions.
        args: Arguments dict from the Claude tool_use content block.
        infoway_client: An initialized InfowayClient instance.

    Returns:
        JSON string of the API response, or an error message string.
    """
    try:
        result = _dispatch(name, args, infoway_client)
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as exc:
        return json.dumps({"error": str(exc)}, ensure_ascii=False)


def _dispatch(name: str, args: dict[str, Any], client: InfowayClient) -> Any:
    """Route a tool call to the appropriate SDK method."""

    if name == "get_stock_trade":
        return client.stock.get_trade(args["codes"])

    if name == "get_market_temperature":
        return client.market.get_temperature(market=args.get("market", "HK,US,CN,SG"))

    if name == "get_market_breadth":
        return client.market.get_breadth(market=args["market"])

    if name == "get_industry_list":
        return client.plate.get_industry(
            market=args["market"], limit=args.get("limit", 200)
        )

    if name == "get_company_overview":
        return client.stock_info.get_company(symbol=args["symbol"])

    if name == "get_stock_valuation":
        return client.stock_info.get_valuation(symbol=args["symbol"])

    if name == "get_stock_ratings":
        return client.stock_info.get_ratings(symbol=args["symbol"])

    if name == "get_stock_panorama":
        return client.stock_info.get_panorama(symbol=args["symbol"])

    if name == "get_stock_drivers":
        return client.stock_info.get_drivers(symbol=args["symbol"])

    if name == "search_symbols":
        return client.basic.get_symbols(market=args.get("market"))

    raise ValueError(f"Unknown tool: {name}")
