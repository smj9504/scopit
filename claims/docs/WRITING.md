# Writing the guides

One Markdown file per guide in `src/content/guides/`. The file name becomes the URL: `hidden-damage-found-after-work-starts.md` → `/guides/hidden-damage-found-after-work-starts/`.

A new guide goes up **every two days**. Topics are in [TOPICS.md](TOPICS.md).

## Publish one

1. Copy `src/content/guides/_template.md` to a new file name (lowercase words joined by dashes, no dates).
2. Fill in the front matter. Set `date:` to the day it goes live and `status: published` when the text is final.
3. Add the pictures (below).
4. Run the checks, commit, and push to `main`.

The site rebuilds every morning (`.github/workflows/claims-nightly-rebuild.yml`). A guide whose `date` is today or earlier goes live by itself: page, list, home page, sitemap, and share image. Before that it has no page, and links to it from other guides show as plain text. So links between guides can be written ahead. Never write "draft" or "coming soon".

`date` is the real day it goes online. Don't date a guide in the past to make the list look older.

## Who it is for

`audience: homeowner` (default) or `audience: contractor`. Write each guide for one of them. Out of every three guides, about two are for homeowners and one is for contractors.

- **Homeowner:** someone who has never filed a claim and has a wet kitchen, a letter, or a check in their hand.
- **Contractor:** someone who does good work but is new to insurance paperwork.

## Find the real question first

Before you write, look at what people ask: Reddit (r/HomeImprovement, r/Insurance, r/Restoration, r/Contractor), Facebook groups, contractor and homeowner forums, Quora. Reddit and Facebook often can't be opened by automated tools. Then use forums that can be read, such as ContractorTalk, BiggerPockets, Bogleheads, Houzz, and the search results themselves, and don't claim that you read what you couldn't open.

Use them for the **question**, the worry, and the words people use. Never for the **answer**. Don't quote posts, name users, or link to threads. Answers come from the sources below.

## Rules

- Plain American English. Short sentences. Say what to do, in order. 700 to 1,300 words.
- `##` headings are questions or tasks. They build the table of contents.
- Answer the title in the summary.
- Open every source before you list it, and write only what it says. Prefer state insurance departments (VA SCC, MIA, DISB), NAIC, the Insurance Information Institute, CFPB, FTC, EPA, OSHA, and IICRC. Add new ones to [SOURCES.md](SOURCES.md).
- No invented numbers, prices, or cases. An example is fine when it says it is made up.
- Don't promise coverage, payment, or approval. Policies differ, so tell people what to ask.
- **State deadlines and legal rules** go only in `stateRules`, with `attorneyReview: pending` and `status: draft`, until a lawyer has read them. If a topic can't be written without them, skip it and say so.
- **Contractors don't negotiate claims.** In many states that takes a public adjuster license. They can explain scope, measurements, and price. Never coach them to argue coverage or to settle for the homeowner.
- Don't suggest hiding a deductible, inflating a list, or changing a report.
- No competitor or estimating-software names. Don't say insurers accept Scopit estimates.
- Homeowner pages don't link to `/for-adjusters/notes/`, and notes don't link to `/guides/`. The check fails if they do.
- Link to one or two other guides with a normal Markdown link.

## Pictures

Every guide has a realistic 3D scene and at least one more visual. Write them in the front matter under `visuals:`. The first one is shown at the top and on the share image. Put each later one in the text with a line that has only `[[visual:its-id]]`. The build fails if one is missing or misplaced.

| `type` | Use it for |
| --- | --- |
| `scene` | A realistic room or desk with numbered pins. Names and spots are in `src/components/visuals/scenes.json` |
| `steps` | Things that happen in order (3 to 7) |
| `compare` | Two or three short lists side by side. `mark: "yes"`, `"no"`, or `dot` |
| `bars` | Amounts on one scale, in `usd`, `days`, or `sqft` |
| `document` | A sample form, letter, or table with numbered notes |

**Scenes.** Prefer a new scene made for the guide. How to: [tools/scenes/README.md](../tools/scenes/README.md). You can use one from the library when it really fits and none of the last six guides had it at the top. Look at every new picture closely before you use it: nothing floats, nothing goes through anything else, and sizes are right.

The page adds "3D illustration, not a photo of a real loss" under each scene. Never describe one as a real job. Don't use stock photos or image generators.

Icons for `steps` and `compare` are the names in `src/components/visuals/icons.ts`. Numbers in a picture have to match the text.

## Check before you push

```bash
npm run ci
```

A guide with a future date isn't built, so set its `date` to today for one run, look at the page at phone and desktop width and at its share image (`dist/og/guides/<slug>.png`), and set the date back.

## The scheduled task

A cloud scheduled task, "Scopit Claims guides", runs every two days. It keeps the next slots filled about six days ahead:

1. It reads the last `date` in `src/content/guides/`. The next slot is two days later.
2. It takes the next topic from TOPICS.md, looks for what people ask, checks the sources, writes the guide, and makes the pictures.
3. It runs the checks, marks the topic done, and pushes to `main`.

So you can read each guide in the repository a few days before it goes live. To stop one, set `status: draft` or delete the file and push. To steer the topics, edit TOPICS.md.
