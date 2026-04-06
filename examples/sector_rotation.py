#!/usr/bin/env python3
"""CLI example: sector rotation analysis.

Usage:
    export ANTHROPIC_API_KEY="sk-ant-..."
    export INFOWAY_API_KEY="your-infoway-key"
    python examples/sector_rotation.py US
    python examples/sector_rotation.py HK
"""

from __future__ import annotations

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from advisor.agent import InvestmentAdvisor
from advisor.analysis import sector_rotation
from advisor.report import format_report


def main() -> None:
    market = sys.argv[1] if len(sys.argv) > 1 else "US"

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY environment variable is required.")
        sys.exit(1)
    if not os.environ.get("INFOWAY_API_KEY"):
        print("Error: INFOWAY_API_KEY environment variable is required.")
        sys.exit(1)

    print(f"Analyzing sector rotation for {market} market... (this may take a moment)\n")

    with InvestmentAdvisor() as advisor:
        content = sector_rotation(advisor, market)

    report = format_report(title=f"Sector Rotation Analysis: {market}", content=content)
    print(report)


if __name__ == "__main__":
    main()
