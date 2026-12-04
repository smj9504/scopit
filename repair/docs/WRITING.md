# Writing the daily guide

One Markdown file per guide in `src/content/articles/`. The file name becomes the URL: `water-leak-first-24-hours.md` → `/guides/water-leak-first-24-hours/`.

## Publish one a day

1. Copy `src/content/articles/_template.md` to a new file name (lowercase words joined by dashes, no dates).
2. Fill in the front matter. Set `date:` to the day it should go live and `status: published` when the text is final.
3. Commit and push to `main`.

Every morning at about 6 a.m. Eastern the site rebuilds (`.github/workflows/repair-daily-publish.yml`) and every guide whose `date` is today or earlier goes live: page, guide list, topic page, sitemap, RSS feed, `llms.txt`, and its share image. So you can write a week of guides on Sunday, date them Monday to Sunday, and push once.

A guide with `status: draft`, or a `date` still in the future, gets no page, no list entry, and no share image, and links to it from other guides show as plain text until it is live. Never publish wording like "draft" or "coming soon".

## Front matter

| Field | Rule |
| --- | --- |
| `title` | Up to 80 characters. Start with the words people search: “Roof leak after a storm: …”. |
| `description` | 50–160 characters. Shown in Google and link previews. |
| `summary` | One to three sentences that answer the title directly. Shown first on the page; AI search tools often quote it. |
| `category` | One topic: `roofing`, `siding`, `gutters`, `water-damage`, `plumbing`, `electrical`, `hvac`, `mold`, `fire-smoke`, `drywall-paint`, `flooring`, `windows-doors`, `kitchen-bath`, `deck-fence`, `handyman`, `general`, `insurance-claims`, `maintenance`. A trade topic adds a “Find roofers” box that links to the directory. |
| `date`, `updated` | `date` = goes live; `updated` = last checked. |
| `sources` | At least one, `https` only. Open every link before you publish. Prefer government and trade bodies (EPA, FEMA, Ready.gov, FTC, state agencies, NRCA, utilities). |
| `faq` | Two or three real questions answered in the text. They become FAQ rich results. |
| `related` | File names of other guides (without `.md`). |
| `photo` | Optional `{ src, alt }`. Only a real photo you have the rights to; no stock, no AI images. Otherwise the topic's drawing is used for the share image. |
| `claimLoss` | Optional: `water`, `wind-hail`, or `fire`. Use it when the damage is the kind home insurance often pays for (burst pipe, storm, fire). Adds a “Could insurance pay for this?” box that links to public adjusters on Scopit Claims, filtered to that loss. |
| `claimLead` | Optional, with `claimLoss`: the box's first sentence, when the default doesn't fit the guide. Defaults: water “A burst pipe or a supply line that suddenly breaks is often covered by home insurance.”, wind-hail “Wind and hail damage to a roof is often covered by home insurance.”, fire “Fire and smoke damage is often covered by home insurance.” Write one sentence a listed source backs up, for example “Water damage inside the house from an ice dam is often covered by home insurance.” |

## Writing so people (and Google and ChatGPT) use it

- Write for the owner standing in front of the problem. Plain words, short sentences, numbered steps when order matters.
- `##` headings are questions or tasks people search for. They build the table of contents.
- Say clearly when to stop and call a pro: electricity, gas, roofs, structural damage, sewage, mold over about 10 sq ft.
- Drying after a leak is a water mitigation company's job, not the owner's. Owners stop the water, take photos, and move belongings; never tell them to dry walls or floors themselves with fans.
- When the damage was sudden (burst pipe, failed supply line, storm, fire), tell the owner to check the deductible and ask a local public adjuster, free, whether insurance can pay before they pay for the work themselves. Set `claimLoss`.
- No made-up numbers, prices, or legal rules. If you give a number, cite it.
- Link to one or two other guides with a normal Markdown link: `[main shut-off valve](/guides/main-water-shut-off-valve/)`.
- Don't name competitors or promise results.

## Automatic daily guides

A cloud scheduled task, “Scopit Repair daily guides” (https://claude.ai/code/routines/trig_01MoL4NnXRfP7SN5wzNdHV2U), runs every day at 08:30 UTC (3:30 a.m. Eastern in winter). It keeps each of the next three days stocked with two guides:

1. It counts the published guides dated tomorrow, the day after, and the day after that, and writes the missing ones (at most 4 a run, normally 2 for the third day).
2. It takes topics from [TOPICS.md](TOPICS.md), follows every rule in this file, opens every source, and records them in [SOURCES.md](SOURCES.md).
3. It runs the build and `verify` (once with the new guides dated today, so their pages are rendered and checked), then commits to `main` and pushes.

So each guide is in the repository one to three days (normally three) before it goes live. To read one first, look at the newest `Repair guides: schedule …` commit. To stop a guide, delete its file or set `status: draft` and push before its date; the next run fills the gap. To steer the topics, edit TOPICS.md. A missed run is made up the next day.

## Asking Claude to write one

Point Claude at this file and say how many and which dates, for example: “repair/docs/WRITING.md 보고 다음 주 월~금 칼럼 5개 써줘. 지붕, 사이딩, 배관, 곰팡이, 보험청구 하나씩.” Read each one before it is pushed. Guides you date in the next three days count toward the daily task's two a day.

## Check before you push

```bash
npm run build && npm run verify
```

The build fails if the front matter is wrong (missing source, description too long, unknown category).
