#!/usr/bin/env python3
"""What changed in MJ Estimate (SimpleWorks) since Scopit last took it in.

For a tool (bathroom, cabinet or prices) it lists MJ's commits after the
commit recorded in synced.json that touch the tool, and every file they
changed with the Scopit file it maps to, and whether that file exists.

    python mj_changes.py bathroom
    python mj_changes.py cabinet --mj ../mj-estimate
    python mj_changes.py all --since 65a8b791     # override the recorded commit

Read-only: it runs git log/show in the MJ repo and looks at Scopit's files.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCOPIT = SKILL.parents[2]  # .claude/skills/<skill> -> repo root

# The paths in MJ that belong to each tool (git pathspecs)
TOOL_PATHS = {
    "bathroom": [
        "backend/app/domains/bathroom_estimate",
        "frontend/src/components/bathroom-estimate",
        "frontend/src/pages/BathroomEstimateDetail.tsx",
        "frontend/src/pages/BathroomEstimateList.tsx",
        "frontend/src/types/bathroomEstimate.ts",
        "frontend/src/types/bathroomSketch.ts",
        "frontend/src/services/bathroomEstimateService.ts",
        "backend/tests/test_bathroom_*",
        "frontend/e2e/bathroom-*",
    ],
    "cabinet": [
        "backend/app/domains/cabinet_estimate",
        "frontend/src/components/cabinet-estimate",
        "frontend/src/pages/CabinetEstimateDetail.tsx",
        "frontend/src/pages/CabinetEstimateList.tsx",
        "frontend/src/types/cabinetEstimate.ts",
        "frontend/src/types/cabinetSketch.ts",
        "frontend/src/services/cabinetEstimateService.ts",
        "frontend/src/services/cabinetSketchService.ts",
        "frontend/src/hooks/useCabinetSketchState.ts",
        "backend/tests/test_cabinet_*",
        "frontend/e2e/cabinet-*",
    ],
    # Shared by both tools: company prices (price books) and the product library
    "prices": [
        "backend/app/domains/unit_prices",
        "backend/app/domains/product_library",
        "frontend/src/pages/UnitPrices.tsx",
        "frontend/src/pages/ProductLibrary.tsx",
        "frontend/src/services/unitPriceService.ts",
        "frontend/src/services/productLibraryService.ts",
        "frontend/src/types/productLibrary.ts",
        "frontend/src/types/unitPrices.ts",
        "backend/tests/test_unit_prices*",
        "backend/tests/test_product_library*",
    ],
}

# Words in a migration that put it with a tool (its tables)
TABLE_WORDS = {
    "bathroom": ["bathroom_estimate"],
    "cabinet": ["cabinet_estimate", "cabinet_sketch"],
    "prices": ["unit_price", "price_book", "product_librar"],
}

# MJ path prefix -> Scopit path prefix, the longest match wins
PATH_MAP = [
    ("backend/app/domains/bathroom_estimate/", "backend/app/domains/tools/modules/bathroom_estimate/"),
    ("backend/app/domains/cabinet_estimate/", "backend/app/domains/tools/modules/cabinet_estimate/"),
    ("frontend/src/components/bathroom-estimate/", "frontend/src/components/features/tools/bathroom-estimate/"),
    ("frontend/src/components/cabinet-estimate/", "frontend/src/components/features/tools/cabinet-estimate/"),
    ("frontend/src/pages/BathroomEstimateDetail.tsx", "frontend/src/pages/app/tools/bathroom/BathroomEstimateDetailPage.tsx"),
    ("frontend/src/pages/BathroomEstimateList.tsx", "frontend/src/pages/app/tools/bathroom/BathroomEstimateListPage.tsx"),
    ("frontend/src/pages/CabinetEstimateDetail.tsx", "frontend/src/pages/app/tools/cabinet/CabinetEstimateDetailPage.tsx"),
    ("frontend/src/pages/CabinetEstimateList.tsx", "frontend/src/pages/app/tools/cabinet/CabinetEstimateListPage.tsx"),
    ("frontend/src/pages/UnitPrices.tsx", "frontend/src/pages/app/tools/UnitPricesPage.tsx"),
    ("frontend/src/pages/ProductLibrary.tsx", "frontend/src/pages/app/tools/cabinet/ProductLibraryPage.tsx"),
    # Same place in both
    ("backend/app/domains/unit_prices/", "backend/app/domains/unit_prices/"),
    ("backend/app/domains/product_library/", "backend/app/domains/product_library/"),
    ("backend/tests/", "backend/tests/"),
    ("backend/alembic/versions/", "backend/alembic/versions/"),
    ("frontend/src/types/", "frontend/src/types/"),
    ("frontend/src/services/", "frontend/src/services/"),
    ("frontend/src/hooks/", "frontend/src/hooks/"),
    ("frontend/e2e/", "frontend/e2e/"),
]


def scopit_path(mj_path: str):
    for mj_prefix, scopit_prefix in sorted(PATH_MAP, key=lambda p: -len(p[0])):
        if mj_path == mj_prefix or mj_path.startswith(mj_prefix):
            return scopit_prefix + mj_path[len(mj_prefix):]
    return None


def git(mj: Path, *args: str) -> str:
    out = subprocess.run(["git", "-C", str(mj), *args], capture_output=True, text=True, encoding="utf-8")
    if out.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed in {mj}:\n{out.stderr.strip()}")
    return out.stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tool", choices=[*TOOL_PATHS, "all"])
    ap.add_argument("--mj", default=str(SCOPIT.parent / "mj-estimate"), help="the MJ Estimate checkout")
    ap.add_argument("--since", help="MJ commit to start after (default: synced.json)")
    args = ap.parse_args()

    mj = Path(args.mj).resolve()
    if not (mj / ".git").exists():
        sys.exit(f"No MJ Estimate checkout at {mj} (pass --mj)")
    synced = json.loads((SKILL / "synced.json").read_text(encoding="utf-8"))
    tools = list(TOOL_PATHS) if args.tool == "all" else [args.tool]

    for tool in tools:
        since = args.since or synced[tool]["mj_commit"]
        paths = TOOL_PATHS[tool]
        when = "" if args.since else f" ({synced[tool].get('mj_date', '?')})"
        print(f"=== {tool}: MJ commits after {since}{when} ===")
        log = git(mj, "log", "--reverse", "--format=%h|%cs|%s", f"{since}..HEAD", "--", *paths).strip()
        if not log:
            print("  Nothing new.\n")
            continue
        commits = [line.split("|", 2) for line in log.splitlines()]
        for sha, date, subject in commits:
            print(f"  {sha} {date} {subject}")
        files = git(mj, "diff", "--name-status", f"{since}..HEAD", "--", *paths).strip().splitlines()
        # Migrations land outside the tool's paths: those added since that touch its tables
        migrations = []
        for row in git(mj, "diff", "--name-status", "--diff-filter=A", f"{since}..HEAD",
                       "--", "backend/alembic/versions").strip().splitlines():
            path = row.split("\t")[-1]
            body = git(mj, "show", f"HEAD:{path}").lower()
            if any(word in body for word in TABLE_WORDS[tool]):
                migrations.append(row)
        print(f"\n  Files ({len(files)}), MJ -> Scopit:")
        for row in files + [m for m in migrations if m not in files]:
            status, *names = row.split("\t")
            mj_file = names[-1]
            target = scopit_path(mj_file)
            if target is None:
                note = "no mapping - decide by hand"
            elif (SCOPIT / target).exists():
                note = "exists"
            else:
                note = "missing in Scopit"
            print(f"  {status:<5} {mj_file}\n        -> {target or '?'}  [{note}]")
        print()
    print("Latest MJ commit:", git(mj, "log", "-1", "--format=%h %cs %s").strip())


if __name__ == "__main__":
    main()
