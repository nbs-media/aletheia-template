---
owner: Operations
last_reviewed: 2026-12-20
review_every: 365d
source: "Starter template initial setup"
tier: fleet
---
# Standing Operating Rules

> **Example Data Notice:** Replace or customize these starter rules to match how your business and AI assistants operate.

## 1. Aletheia Is the Source of Truth
- Check this repository before quoting any price, policy, offer detail, deadline, or prior decision.
- When agent memory and this repository disagree, this repository wins.

## 2. Never Guess — Use `UNVERIFIED`
- If a fact, date, email, or commitment is not on record here, write `UNVERIFIED` and verify it with the owner.
- Do not invent numbers, dates, or quotes.

## 3. Log Every Confirmed Decision with a Verbatim Source
- Save the exact words in `sources/YYYY-MM-DD-<short-topic>.md`.
- Add a dated bullet under `## Decisions` in `decisions.md` (or the relevant client/product file):
  `- YYYY-MM-DD, <topic>: <decision>. <Speaker>: "<exact words>" ([source](sources/<file>.md))`
- Add a `Cited in:` link at the bottom of the source note pointing back to the file that cites it.

## 4. Keep Every Note Fresh and Valid
- Every Markdown note (except `README.md`) starts with the 5 required YAML front-matter fields documented in [schemas/notes.md](schemas/notes.md).
- Update `last_reviewed` whenever you verify or edit a note.
- Keep CI green on `main` (`scripts/check_front_matter.py` and `scripts/check_repo_health.py`).
