# Hands-on QA: redraw SimpleWorks jobs in local Scopit

The point is to use the tool as a contractor would, and to notice what
breaks, misleads or loses work. That means rebuilding a real job from
SimpleWorks by hand, not pushing data through the API. Copying data through
the API proves the calculator. Drawing it by hand also tests the sketch,
the forms, saving and every button around them, and that's where the bugs
were.

## Contents
- Set up
- Read a SimpleWorks estimate
- Draw it in Scopit
- What to exercise
- Driving the sketch canvas
- When something looks wrong
- Report

## Set up

1. Load the Chrome tools in one ToolSearch call: `tabs_context_mcp`,
   `tabs_create_mcp`, `navigate`, `computer`, `browser_batch`, `find`,
   `read_page`, `get_page_text`, `javascript_tool`, `read_network_requests`,
   `tabs_close_mcp`. Then call `tabs_context_mcp` with `createIfEmpty`, and
   work in tabs you create.
2. Start the local app with the Browser preview tools: `preview_start`
   `scopit-backend-sqlite`, then `scopit-frontend` (`.claude/launch.json`).
   The backend doesn't reload code. If it was already running from before
   your changes, `preview_stop` it and start it again.
3. Open `http://localhost:3001/app/tools/bathroom_estimate` (or
   `cabinet_estimate`) in Chrome. Sign in with the local test account that
   `scripts/devserver.py` seeds (its `TEST_EMAIL` / `TEST_PASSWORD`). That's
   local test data, fine to type.
4. `scopit-backend-sqlite` in `.claude/launch.json` may point at a
   scratchpad that has since been cleared. If so, run this skill's
   `scripts/devserver.py` instead: a throwaway SQLite database in
   `<temp>/scopit-dev` (or `SCOPIT_DEV_DIR`), on :8001 (or `SCOPIT_DEV_PORT`).
   It needs a Python with `backend/requirements.txt` installed. If there is
   none, create a venv in the session's scratchpad, install them there, and
   point the launch.json entry at that venv's python and this script.

## Read a SimpleWorks estimate (read-only)

- List: `https://simple-works.vercel.app/bathroom-estimates` (cabinet:
  sidebar Estimates → Cabinet). Open one, and look at its Sketch tab and each
  settings tab: screenshots show how it was drawn.
- Exact numbers: in the SimpleWorks tab, `fetch` the API with
  `Authorization: Bearer ${localStorage.getItem('auth_token')}` from
  `https://mjestimate-backend.onrender.com/api/bathroom-estimates/<id>`
  (cabinet: `/api/cabinet-estimates/<id>`). Use GET only.
- `javascript_tool` output is cut at about 1000 characters. Keep the
  estimate in `window.__e`, then print small pieces: the sketch's walls,
  each fixture's `type @x,y rotation width×height` and properties, and only
  the fields that aren't null or false.
- Plan units are pixels at `settings.pixelsPerFoot` (usually 40), so a wall
  from x 120 to 695 is 14' 4½".

## Draw it in Scopit

Rebuild it the way a user would: New estimate → address and Project Info →
Sketch (draw the room corner by corner, or start from a layout) → add each
fixture or cabinet, set its size and rotation in the inspector, and drag it
into place → then every settings tab, set to SimpleWorks' values. Save as
you go.

Compare the sketch's takeoff (room SF, tile, glass, surround and deck SF)
with SimpleWorks' at each step. A mismatch there is usually a sketch bug,
cheaper to find now than in the totals.

## What to exercise

Note anything broken, misleading or lost, even if it's outside the step at
hand.

Bathroom:
- Sketch: room by corners, layouts, walls, Split and push a piece out,
  niches, doors (double), windows, mirrors, lights (vanity bar, location),
  cabinets, soffits, Mark (drywall, insulation, damage), undo/redo, 3D view.
- Every tab's settings follow the sketch, and the sketch follows them back.
- Calculate; Result tab line items; edit or add a line by hand.
- Several bathrooms on one job: + Bathroom, the job lines (dumpster,
  permit, trip, lead RRP) on the first and $0 lines on the others; delete one
  and see the others follow.
- Insurance restoration plus Upgrade option, the Products tab and the
  product library (add a product by hand), Compare, the Remodel type.
- A house fact (year built, zip, address) changed on one bathroom, then
  check every estimate's status and total.
- PDFs: detailed, clean, proposal, the job PDF, one bathroom alone. Check
  them via the export endpoints (`fetch`, look at status, size and the
  `%PDF-` header) rather than downloading files.
- To estimate (the Scopit estimate's total and tax), Clone, delete, the list
  page (names, totals, dates, status), save and reload (nothing lost).

Cabinet: the same idea. Walls, cabinets and appliances on the sketch; front
elevations and 3D; restoration and options from the product library; compare;
PDF quote, design quote, customer proposal; purchase order (Excel); To
estimate; clone, delete, list, save and reload.

## Driving the sketch canvas

- It's a Konva canvas.
  `const s=Konva.stages[0], r=s.container().getBoundingClientRect(), k=1568/innerWidth`.
  A plan point `(x, y)` is at screen
  `((r.x + s.x() + x*s.scaleX())*k, (r.y + s.y() + y*s.scaleY())*k)` in
  screenshot coordinates. Read the transform again after anything that
  zooms or fits the view.
- Wait about 0.6 s between corner clicks. Two quick clicks count as a
  double-click and finish the room early. If that happens, undo and reload
  the page to reset the view.
- The mouse wheel over the canvas pans the plan, not the page. Scroll the
  page outside the canvas, or with `window.scrollBy`.
- Set exact sizes and rotations in the inspector rather than by dragging
  handles. Then drag the fixture's body into place; it snaps to walls.
- After choosing from a dropdown or toggling a field, take a screenshot
  before the next click: the layout often shifts.

## When something looks wrong

1. Reproduce it once more, on purpose.
2. Check SimpleWorks for the same behaviour. A bug both share is still a
   bug, but say so: the owner may fix it in MJ too.
3. Find the cause in the code before reporting. A stale SimpleWorks result
   or a default value often explains a "difference" that isn't a bug.
4. For saved data, check what the API returns (`fetch` with the token from
   `localStorage['scopit-auth']` → `state.accessToken`). It shows whether a
   value was really saved or only displayed.

## Report

Write to the user in Korean. Keep it short and concrete:

```
## 심각 (돈이 틀리게 나가거나 데이터가 사라지는 것)
1. **<한 줄 요약>** — 재현: … → 결과: … (기대: …). SimpleWorks도 동일/다름. 원인: `file:line`.

## 보통 (기능은 되지만 틀리거나 헷갈리는 것)
…

## 사소 (문구, 레이아웃)
…

## 정상 동작 확인
<한두 문단: 확인한 기능들>

아직 안 본 것: …
```

Then ask which to fix. Don't fix anything before they answer.
