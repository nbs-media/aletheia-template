---
owner: Operations
last_reviewed: 2026-12-20
review_every: 365d
source: "Starter template initial setup"
tier: fleet
---
# Front-Matter Schema & Folder Conventions

Enforced automatically by `scripts/check_front_matter.py` and `scripts/check_repo_health.py` in CI.

Use `UNVERIFIED` wherever a fact is unknown. Never guess.

## Required Front Matter on Every `.md` Note

Every Markdown note (excluding `README.md`) must begin with YAML front matter containing these 5 required fields:

| Field | Format / Rule |
|---|---|
| `owner` | Person, role, or team responsible for keeping the note accurate |
| `last_reviewed` | `YYYY-MM-DD` date the note was last verified |
| `review_every` | Review interval as `<n>d`, e.g. `30d`, `90d`, `180d`, `365d` |
| `source` | Short description of where the note's content came from |
| `tier` | One of `fleet`, `client`, `product`, or `owner` |

Optional field on any note:
- `related`: YAML list of repo-relative file paths linked to this note (counts toward bidirectional link checks).

## `sources/*.md` (Verbatim Source Notes)

Additional required fields (exempt: `README.md`, `index.md`):

| Field | Rule |
|---|---|
| `source_date` | `YYYY-MM-DD` or `UNVERIFIED` |
| `source_link` | URL, meeting title, email subject, or `UNVERIFIED` |
| `said_by` | Speaker or author name, or `UNVERIFIED` |

Body convention:
1. Include the exact quote in a Markdown blockquote (`>`).
2. End with a back-link: `Cited in: [decisions.md](../decisions.md#decisions)`.

## `people/*.md` (Contacts & Open Promises)

Additional required fields (exempt: `README.md`, `index.md`):

| Field | Rule |
|---|---|
| `person` | Full name |
| `org` | Company or practice name |
| `role` | Title or role (`UNVERIFIED` allowed) |
| `email` | Email address (`UNVERIFIED` allowed) |

Open-promise checkbox format:
`- [ ] <commitment> — owner: <who>; made: YYYY-MM-DD; due: YYYY-MM-DD; source: sources/<file>.md`

Change `[ ]` to `[x]` once completed.

## `inbox/*.md` (Quick Capture)

Drop rough notes in `inbox/` when moving fast, then file them into `decisions.md`, `sources/`, or `people/` during your regular review.

## `## Decisions` Entry Format

Use one dated bullet per confirmed decision in `decisions.md`, `client.md`, or `product.md`:

`- YYYY-MM-DD, <topic>: <summary of decision>. <Speaker>: "<verbatim quote>" ([source](sources/<file>.md))`
