# Porting MJ commits into Scopit

## Contents
- Path map
- What Scopit keeps of its own
- How to port a commit
- Migrations
- Tests
- Finishing

## Path map

`scripts/mj_changes.py` prints the Scopit path for every changed MJ file. The rules it uses:

| MJ Estimate | Scopit |
|---|---|
| `backend/app/domains/bathroom_estimate/` | `backend/app/domains/tools/modules/bathroom_estimate/` |
| `backend/app/domains/cabinet_estimate/` | `backend/app/domains/tools/modules/cabinet_estimate/` |
| `backend/app/domains/unit_prices/`, `product_library/` | same path |
| `frontend/src/components/bathroom-estimate/` | `frontend/src/components/features/tools/bathroom-estimate/` |
| `frontend/src/components/cabinet-estimate/` | `frontend/src/components/features/tools/cabinet-estimate/` |
| `frontend/src/pages/BathroomEstimateDetail.tsx` / `List` | `frontend/src/pages/app/tools/bathroom/BathroomEstimateDetailPage.tsx` / `ListPage` |
| `frontend/src/pages/CabinetEstimateDetail.tsx` / `List` | `frontend/src/pages/app/tools/cabinet/CabinetEstimateDetailPage.tsx` / `ListPage` |
| `frontend/src/pages/UnitPrices.tsx` | `frontend/src/pages/app/tools/UnitPricesPage.tsx` |
| `frontend/src/pages/ProductLibrary.tsx` | `frontend/src/pages/app/tools/cabinet/ProductLibraryPage.tsx` |
| `frontend/src/types/`, `services/`, `hooks/`, `backend/tests/`, `frontend/e2e/` | same path |

A file marked "no mapping" or "missing in Scopit" is a new file or one MJ
keeps somewhere else. Find where Scopit would keep it (`grep` for what it
exports), or create it at the mapped path.

## What Scopit keeps of its own

Scopit is a multi-company product; MJ is one company's internal tool. These
differences are deliberate. A port has to carry MJ's change across them,
never overwrite them. The latest parity commit lists the current set:
`git log --grep=SimpleWorks -i` in Scopit.

- **Company scoping.** Scopit services take `(db, company_id)`, and every
  query goes through the service's `_query()`, which filters by company. A
  new query in MJ that reads `BathroomEstimate` directly has to use
  `self._query()` (or filter by `company_id`) here. One company must never
  see another's estimates, customers, prices or products. There are tests
  for this ("another company…").
- **Customer and claim number.** MJ links an estimate to its own `claim_id`
  and client. Scopit has `customer_id` (Scopit customers) and a free-text
  `claim_number`, and a job of several bathrooms is grouped by claim number
  or, with none, the address.
- **API shape.** MJ routes live under `/api/bathroom-estimates` and take
  `session: DatabaseSession` and `get_current_user`. Scopit mounts
  `/tools/bathroom-estimate` (and `/tools/cabinet-estimate`) with
  `db: Session` and `Depends(_gate)` (`require_tool_access`). A new MJ route
  gets the Scopit form, and the frontend service keeps Scopit's `BASE_URL`.
- **"To estimate".** Scopit turns a calculated estimate into a Scopit
  estimate (`send-to-estimate`), with no sales tax on that estimate. MJ has
  no equivalent; keep it working when line items or totals change shape.
- **Hidden features.** The cabinet AI photo (Gemini) is on hold and hidden
  in Scopit (see `PRODUCT.md`). Don't surface it again with a port.
- **Language and copy.** Scopit's UI is English. MJ has Korean labels, help
  text and toasts. Translate them into plain English that matches Scopit's
  copy around them. The bathroom QA found leftover Korean on the Plumbing
  tab, so search the ported diff for Hangul before committing:
  `git diff main | grep -nP '[\x{AC00}-\x{D7A3}]'`.
- **Python 3.11.** Scopit's backend runs on 3.11. Avoid syntax or library
  calls newer than that.
- **Imports.** Scopit's frontend imports with the `@/` alias
  (`@/types/bathroomSketch`). MJ uses relative paths in places.

## How to port a commit

For each MJ commit, oldest first:

1. `git -C ../mj-estimate show <sha>`: read the message, then the diff.
2. For each file, compare MJ's file before the commit with Scopit's file
   now. If they were identical (pricing tables often are), the MJ diff
   applies as is. Rewrite the paths and use
   `git apply --reject --directory=...`, or simply make the same edits.
   Otherwise, make the same change by hand, around Scopit's differences.
3. Keep MJ's intent, names and numbers (prices, rates, rules) exactly. They
   are the owner's decisions. When MJ's change conflicts with one of
   Scopit's differences above, keep Scopit's difference and adapt MJ's
   change to it. When you can't tell, ask the user rather than guess.
4. Port MJ's tests with the code (backend `tests/`, frontend `*.test.ts`).
   Scopit's backend tests run on a throwaway SQLite database
   (`tests/bathroom_db.py`, `tests/cabinet_db.py`). Port MJ's tests that
   need its database onto those, and add the company-scoping cases.

Porting several commits in one Scopit commit is fine. The last parity
commit did 26 in one. Do say in the commit message which MJ commits it
covers.

## Migrations

Scopit has its own Alembic chain, so never copy MJ's revision files. For each
schema change in MJ, write a Scopit migration in `backend/alembic/versions/`
on Scopit's current head (`alembic heads` in `backend/`). Scopit's tables
carry `company_id`; check the existing migrations for the tool
(`add_bathroom_estimator.py`, `add_cabinet_estimator.py`, `add_unit_prices.py`)
for the style. Mention the migration in the commit message: deploying `main`
runs it.

## Tests

- Backend: use the Python the local backend runs with. That's the
  `runtimeExecutable` of `scopit-backend-sqlite` in `.claude/launch.json`.
  From `backend/`, run
  `<python> -m pytest tests -q -p no:warnings -k "bathroom or cabinet or unit_price or product"`.
- Frontend, from `frontend/`: `npx vitest run src/components/features/tools`
  and `npx tsc --noEmit -p .`.
- A port that adds behaviour needs a test that fails without it. When
  something is fixed during QA, confirm its test fails on the old code
  (stash the fix, run the test, restore).

## Finishing

- `PRODUCT.md`: update the "Ported from MJ Estimate (date)" note on the
  tool's line, and add a line for anything new a user would notice.
- `synced.json`: set `mj_commit`, `mj_date` and `scopit_commit` for each tool
  you synced.
- Commit message: what the round brings, in plain words. Then the MJ commit
  range, what Scopit kept of its own, and anything found and fixed while
  testing.
