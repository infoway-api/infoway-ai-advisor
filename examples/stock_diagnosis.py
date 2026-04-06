#!/usr/bin/env python3
"""CLI example: comprehensive single-stock diagnosis.

Usage:
    export ANTHROPIC_API_KEY="sk-ant-..."
    export INFOWAY_API_KEY="your-infoway-key"
    python examples/stock_diagnosis.py AAPL.US
    python examples/stock_diagnosis.py 700.HK
"""

from __future__ import annotations

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from advisor.agent import InvestmentAdvisor
from advisor.analysis import stock_diagnosis
from advisor.report import format_report


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python examples/stock_diagnosis.py <SYMBOL>")
        print("Example: python examples/stock_diagnosis.py AAPL.US")
        sys.exit(1)

    symbol = sys.argv[1]

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY environment variable is required.")
        sys.exit(1)
    if not os.environ.get("INFOWAY_API_KEY"):
        print("Error: INFOWAY_API_KEY environment variable is required.")
        sys.exit(1)

    print(f"Running stock diagnosis for {symbol}... (this may take a moment)\n")

    with InvestmentAdvisor() as advisor:
        content = stock_diagnosis(advisor, symbol)

    report = format_report(title=f"Stock Diagnosis: {symbol}", content=content)
    print(report)


if __name__ == "__main__":
    main()
