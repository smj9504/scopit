---
name: simpleworks-sync
description: Keep Scopit's Bathroom and Cabinet (kitchen) Estimators in step with MJ Estimate (SimpleWorks, ../mj-estimate), where the owner keeps improving them, then QA the result by hand. Port MJ's new commits into Scopit, then redraw real SimpleWorks estimates in the local Scopit app through Chrome and hunt for broken behaviour. Use this whenever the user says SimpleWorks or MJ Estimate changed or got a new feature, asks to bring or sync it over ("SimpleWorks 기능 개선했어", "MJ에서 바뀐 거 가져와", "parity", "동일하게 적용"), or asks to QA, test or check the bathroom or kitchen cabinet estimator ("QA 해줘", "실제로 그려보면서 테스트", "버그 찾아줘"), even when only one of the two stages is named.
---

# SimpleWorks → Scopit: sync, then QA

Scopit's Bathroom Estimator, Cabinet Estimator, and their company prices
(price books) and product library were ported from the owner's MJ Estimate,
deployed as SimpleWorks (https://simple-works.vercel.app). The owner keeps
improving them in MJ first. This skill brings each round of improvements
into Scopit without losing Scopit's own changes. It then proves the result
works the way a contractor would use it: by drawing real SimpleWorks jobs
by hand in Scopit.

The two stages are separate. Do both by default. Do just one when that's
all the user asks for (for example "QA the cabinet tool").

## Where things are

- MJ Estimate checkout: `../mj-estimate` (beside this repo). Read it, never change it.
- `synced.json` (in this skill): the last MJ commit each tool (`bathroom`,
  `cabinet`, `prices`) has taken in, and when it was last QA'd.
- `scripts/mj_changes.py <bathroom|cabinet|prices|all>`: MJ's commits since
  that commit, and every changed file mapped to its Scopit path (and whether
  that path exists). Run it from the repo root with any Python 3.
- SimpleWorks UI: https://simple-works.vercel.app. Its API is
  https://mjestimate-backend.onrender.com/api/..., with the bearer token in
  `localStorage.auth_token`. The user is signed in to it in their Chrome.

## Stage 1: sync (when MJ has new commits)

1. `git fetch` in both repos. Start a branch off an up-to-date `main` in Scopit.
2. Run `python .claude/skills/simpleworks-sync/scripts/mj_changes.py all`.
   If it shows nothing new, say so and go to QA if asked.
3. Port commit by commit, oldest first. Follow `references/porting.md`, which
   covers the path map, what Scopit keeps of its own, migrations, Korean text,
   and tests. Read each MJ commit's message and diff before touching Scopit:
   its message says what the owner meant, which is what Scopit has to do too.
4. Run the tests (`references/porting.md` → Tests). Then do Stage 2 on the
   features the new commits added, before calling the sync done.
5. Commit. Update `synced.json` (MJ commit and date, Scopit commit) and the
   "Ported from MJ Estimate (date)" lines in `PRODUCT.md` in the same commit.
   Don't merge to `main` or push unless the user asks.

## Stage 2: QA by hand (find what's broken, not price parity)

The user wants QA, not a price comparison. Prices may differ from
SimpleWorks for good reasons: a stale SimpleWorks result, company prices,
rounding. Only chase a price difference if it points at a behaviour bug (a
setting the calculator ignores, a line counted twice). Follow
`references/qa.md`. In short:

1. Run the local Scopit app on the branch under test. Production
   scopit.work may lag `main`, so don't test there, and never create data there.
2. Pick one or two real SimpleWorks estimates. Read their sketch and
   settings from SimpleWorks, read-only.
3. Rebuild each by hand in local Scopit through the UI: draw the room, place
   fixtures or cabinets, and fill every tab. Then exercise everything around
   it: calculate, options and products, several bathrooms or kitchens on a
   job, PDFs, To estimate, clone, delete, list, save and reload.
4. When something looks wrong, check whether SimpleWorks does the same (a
   shared bug) and read the code to find the cause before reporting.
5. Report in Korean by severity, then ask which to fix (see the report format
   in `references/qa.md`). For each fix: write a failing test first, fix it,
   check it in the browser, and record the QA in `synced.json`.

## Ground rules

- SimpleWorks is the owner's live business data. Only read there: never
  save, calculate, clone or delete in it. The same goes for production
  scopit.work. If you create something there by mistake, tell the user;
  don't delete it without asking.
- Leave the user's own Chrome tabs alone. Work in tabs you open, and close
  them when done.
- Merging and pushing to `main` deploys. Do it only when the user asks.
