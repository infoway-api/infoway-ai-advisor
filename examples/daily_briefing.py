#!/usr/bin/env python3
"""CLI example: generate a daily market briefing.

Usage:
    export ANTHROPIC_API_KEY="sk-ant-..."
    export INFOWAY_API_KEY="your-infoway-key"
    python examples/daily_briefing.py
"""

from __future__ import annotations

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from advisor.agent import InvestmentAdvisor
from advisor.analysis import daily_briefing
from advisor.report import format_report


def main() -> None:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY environment variable is required.")
        sys.exit(1)
    if not os.environ.get("INFOWAY_API_KEY"):
        print("Error: INFOWAY_API_KEY environment variable is required.")
        sys.exit(1)

    print("Generating daily market briefing... (this may take a moment)\n")

    with InvestmentAdvisor() as advisor:
        content = daily_briefing(advisor)

    report = format_report(title="Daily Market Briefing", content=content)
    print(report)


if __name__ == "__main__":
    main()
