#!/usr/bin/env python3
"""
LOCKED Commission Calculator for Ismael — 2Cool HVAC
CONFIRMED from COO Carey's "2Cool GM Bonus Worksheet"
Validated against January 2026: $1,260 payout matches exactly.

Structure:
  - Base salary: $100,000/yr
  - Target bonus: $27,212/yr ($2,268/mo)
  - KPI1 = Gross Margin % (50% weight)
  - KPI2 = Revenue (50% weight)
  - 80% HARD floor per KPI (below = $0 for that KPI)
  - 200% cap per KPI
  - Monthly targets vary by month (from budget)

Usage:
  python3 commission_calc.py --gm_actual 69.1 --gm_target 50 --rev_actual 55510 --rev_target 78862
  python3 commission_calc.py --gm_actual 37 --gm_target 50 --rev_actual 104498 --rev_target 94013
"""

import argparse
import json
import sys
from datetime import datetime

# ═══ LOCKED PARAMETERS — CONFIRMED BY CAREY ═══
SALARY = 100000
TARGET_BONUS_ANNUAL = 27212
MONTHLY_TARGET = 2268          # $27,212 / 12
KPI1_WEIGHT = 0.50             # Gross Margin %
KPI2_WEIGHT = 0.50             # Revenue
FLOOR_PCT = 80                 # HARD floor per KPI
CAP_PCT = 200                  # Max per KPI

# Monthly targets from Carey's Inputs tab
MONTHLY_TARGETS = {
    "01": {"gm": 50.0, "rev": 94013.80},
    "02": {"gm": 50.0, "rev": 78861.55},
    "03": {"gm": 44.15, "rev": 96302.78},
    "04": {"gm": 50.0, "rev": 121233.92},
    "05": {"gm": 53.0, "rev": 172920.74},
    "06": {"gm": 53.0, "rev": 192550.51},
    "07": {"gm": 53.0, "rev": 201285.96},
    "08": {"gm": 50.0, "rev": 136185.55},
    "09": {"gm": 44.15, "rev": 147498.80},
    "10": {"gm": 50.0, "rev": 127551.53},
    "11": {"gm": 50.0, "rev": 142081.27},
    "12": {"gm": 48.0, "rev": 121513.61},
}


def calc_commission(gm_actual, gm_target, rev_actual, rev_target):
    """Calculate commission using Carey's exact formula."""

    # Achievement percentages
    gm_achv = min(CAP_PCT, (gm_actual / gm_target * 100)) if gm_target > 0 else 0
    rev_achv = min(CAP_PCT, (rev_actual / rev_target * 100)) if rev_target > 0 else 0

    # 80% HARD floor per KPI
    kpi1_pay = gm_achv if gm_achv >= FLOOR_PCT else 0
    kpi2_pay = rev_achv if rev_achv >= FLOOR_PCT else 0

    kpi1_above = gm_achv >= FLOOR_PCT
    kpi2_above = rev_achv >= FLOOR_PCT

    # Weighted total
    weighted = min(CAP_PCT, kpi1_pay * KPI1_WEIGHT + kpi2_pay * KPI2_WEIGHT)

    # Payout
    payout = round(MONTHLY_TARGET * (weighted / 100))

    return {
        "timestamp": datetime.now().isoformat(),
        "inputs": {
            "gm_actual": gm_actual,
            "gm_target": gm_target,
            "rev_actual": rev_actual,
            "rev_target": rev_target,
        },
        "kpi1_gm": {
            "achievement": round(gm_achv, 1),
            "above_floor": kpi1_above,
            "contributes": round(kpi1_pay * KPI1_WEIGHT, 1),
        },
        "kpi2_rev": {
            "achievement": round(rev_achv, 1),
            "above_floor": kpi2_above,
            "contributes": round(kpi2_pay * KPI2_WEIGHT, 1),
        },
        "weighted": round(weighted, 1),
        "payout": payout,
        "monthly_target": MONTHLY_TARGET,
        "max_possible": MONTHLY_TARGET * 2,
    }


def print_report(r):
    """Print human-readable commission report."""
    k1 = r["kpi1_gm"]
    k2 = r["kpi2_rev"]
    i = r["inputs"]

    print("=" * 55)
    print("  COMMISSION CALCULATION — 2 Cool HVAC")
    print("  $100K salary + $27,212/yr bonus ($2,268/mo)")
    print("=" * 55)
    print()
    print("  KPI1: GROSS MARGIN % (50% weight)")
    print(f"    Actual: {i['gm_actual']:.1f}%  Target: {i['gm_target']:.1f}%")
    print(f"    Achievement: {k1['achievement']:.1f}%", end="")
    if k1['above_floor']:
        print(f"  ✅ Above 80% floor")
    else:
        print(f"  ❌ BELOW 80% floor → $0")
    print(f"    Contributes: {k1['contributes']:.1f}%")
    print()
    print("  KPI2: REVENUE (50% weight)")
    print(f"    Actual: ${i['rev_actual']:,.0f}  Target: ${i['rev_target']:,.0f}")
    print(f"    Achievement: {k2['achievement']:.1f}%", end="")
    if k2['above_floor']:
        print(f"  ✅ Above 80% floor")
    else:
        print(f"  ❌ BELOW 80% floor → $0")
    print(f"    Contributes: {k2['contributes']:.1f}%")
    print()
    print(f"  WEIGHTED: {r['weighted']:.1f}%")
    print(f"  PAYOUT:   $2,268 × {r['weighted']:.1f}% = ${r['payout']:,}")
    print()
    print(f"  ✅ ${r['payout']:,}")
    print("=" * 55)
    print("  Confirmed from Carey's 2Cool GM Bonus Worksheet")
    print("  Validated: Jan 2026 = $1,260 ✓")
    print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="2Cool HVAC Commission Calculator (CONFIRMED)")
    parser.add_argument("--gm_actual", type=float, required=True, help="Actual GM%%")
    parser.add_argument("--gm_target", type=float, default=None, help="GM%% target (auto from budget if omitted)")
    parser.add_argument("--rev_actual", type=float, required=True, help="Actual Revenue MTD")
    parser.add_argument("--rev_target", type=float, default=None, help="Revenue target (auto from budget if omitted)")
    parser.add_argument("--month", type=str, default=None, help="Month 01-12 (default: current)")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    # Auto-detect month targets
    month = args.month or datetime.now().strftime("%m")
    targets = MONTHLY_TARGETS.get(month, {"gm": 50.0, "rev": 78862})

    gm_target = args.gm_target if args.gm_target is not None else targets["gm"]
    rev_target = args.rev_target if args.rev_target is not None else targets["rev"]

    result = calc_commission(
        gm_actual=args.gm_actual,
        gm_target=gm_target,
        rev_actual=args.rev_actual,
        rev_target=rev_target,
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print_report(result)
