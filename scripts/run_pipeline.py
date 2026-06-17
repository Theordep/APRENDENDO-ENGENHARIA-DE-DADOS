#!/usr/bin/env python3
"""Executa o pipeline completo EntregaSATC."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

STEPS = ("landing", "bronze", "silver", "gold", "export")


def main() -> int:
    parser = argparse.ArgumentParser(description="Pipeline EntregaSATC")
    parser.add_argument(
        "--step",
        choices=STEPS + ("all",),
        default="all",
        help="Etapa a executar",
    )
    parser.add_argument(
        "--incremental",
        action="store_true",
        help="Carga incremental (landing parcial + gold append)",
    )
    args = parser.parse_args()

    steps = list(STEPS) if args.step == "all" else [args.step]

    for step in steps:
        if step == "landing":
            from entregasatc.ingestion.landing import run as run_landing

            run_landing(incremental=args.incremental)
        elif step == "bronze":
            from entregasatc.bronze.bronze import run as run_bronze

            run_bronze()
        elif step == "silver":
            from entregasatc.silver.silver import run as run_silver

            run_silver()
        elif step == "gold":
            from entregasatc.gold.gold import run as run_gold

            run_gold(incremental=args.incremental)
        elif step == "export":
            from entregasatc.export.postgres import run as run_export

            run_export()

    print("\n=== Pipeline finalizado ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
