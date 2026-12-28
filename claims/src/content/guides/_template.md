---
# Copy this file. Files that start with "_" are never built. Rules: docs/WRITING.md
title: Up to 80 characters, in the words people search for
audience: homeowner # or contractor
description: 50 to 160 characters, shown in Google and link previews. Say what the reader will be able to do.
summary: One to three sentences that answer the title.
date: 2027-01-03 # the day it goes live
lastReviewed: 2027-01-03 # the day you checked the sources
states: [VA, MD, DC]
lossTypes: [water] # water, fire, wind-hail, contents
status: published
attorneyReview: not-needed # "pending" with status: draft if it states a legal rule
related: [slug-one, slug-two, slug-three]
visuals:
  - id: room # the first visual is shown at the top and on the share image
    type: scene
    title: Up to 60 characters
    note: One line. Says so when names or numbers are made up.
    scene: kitchen-leak # a name in src/components/visuals/scenes.json
    labels:
      - at: source # a spot of that scene
        title: Short name.
        detail: What to look at or do, up to 180 characters.
      - at: close-up
        title: Short name.
        detail: What to look at or do.
  - id: order # shown where the text has [[visual:order]]
    type: steps
    title: Steps in order
    note: One line of context.
    steps:
      - icon: camera # a name in src/components/visuals/icons.ts
        title: First step
        detail: Up to 180 characters.
      - icon: phone
        title: Second step
        detail: Up to 180 characters.
      - icon: check
        title: Third step
        detail: Up to 180 characters.
faq:
  - question: A real question that people ask?
    answer: Two or three sentences.
sources:
  - title: Page title
    publisher: Who publishes it
    url: https://example.gov/
---

## The short answer

Text.

[[visual:order]]
