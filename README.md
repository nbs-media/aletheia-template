# Aletheia — Plain-Markdown Source of Truth for AI Agents

Aletheia is a lightweight, plain-Markdown GitHub repository template for storing the living facts, operating rules, and dated decisions your AI agents (and team) depend on.

Zero databases. Zero proprietary lock-in. Full git version history and automated CI checks on every commit.

---

## The Mental Model

Most AI agent setups fail because they mix three different kinds of information into one place:

| Layer | Purpose | Where it lives |
|---|---|---|
| **Rules** | How to behave (tone, guardrails, workflow steps) | Agent instructions / `rules.md` |
| **Memory** | Scratchpad recall (preferences, recent context, rough notes) | Agent memory |
| **Aletheia (GitHub)** | **What is actually true today** (prices, offers, policies, commitments, dated decisions with verbatim sources) | This repository |

When memory and Aletheia disagree, **Aletheia wins** — because every fact here has an owner, a review date, a verbatim source note, and a git diff showing when and why it changed.

---

## 5-Step Quickstart

1. **Create your repository from this template**
   Click **Use this template** on GitHub and choose **Private** for your internal company or practice facts.
2. **Replace the example data**
   The starter files use a fictional practice (**Harborview Wellness Clinic**) so you can see the exact format. Replace the example entries in `rules.md`, `decisions.md`, and `people/` with your own.
3. **Log your first real decision with a verbatim source**
   Save the exact quote or meeting excerpt in `sources/YYYY-MM-DD-topic.md`, add a dated bullet in `decisions.md` linking to that source, and add a `Cited in:` link in the source note pointing back to `decisions.md`.
4. **Paste the agent rule into your AI assistant(s)**
   Copy the rule block below into each AI assistant's profile or system instructions so it reads this repo before quoting any business fact.
5. **Push or open a PR**
   GitHub Actions runs `scripts/check_front_matter.py` and `scripts/check_repo_health.py` automatically on every push and pull request to verify front matter, review dates, and bidirectional source links.

---

## Copy-Paste Agent Rule Block

Paste this into your AI agent's system prompt, custom instructions, or profile:

```markdown
## Source of Truth (Aletheia)
Before quoting any business fact (pricing, offers, policies, schedules, contact details, or prior decisions) or writing any plan, email, landing page, or brief:
1. Read the relevant Markdown file in our Aletheia repository first. Do not rely on memory alone.
2. If a fact is missing or uncertain, write `UNVERIFIED` and ask — never guess or invent details.
3. Whenever a new decision, policy change, or commitment is confirmed, log the exact words in `sources/YYYY-MM-DD-<topic>.md`, record a dated bullet under `## Decisions` in the relevant file, and link both files to each other in the same commit.
4. Keep the 5-field YAML front matter (`owner`, `last_reviewed`, `review_every`, `source`, `tier`) valid on every note you create or edit.
```

---

## Repository Structure

```text
.
├── index.md                                    # Map of the repo
├── rules.md                                    # Standing operating rules
├── decisions.md                                # Dated business decisions log
├── schemas/
│   └── notes.md                                # Front-matter & folder schema
├── sources/
│   └── 2026-01-01-example-pricing-decision.md  # Verbatim source note (example)
├── people/
│   └── example-contact.md                      # Contact & open promises (example)
├── inbox/
│   └── .gitkeep                                # Drop zone for quick notes to file later
├── templates/
│   └── client-repo/                            # Starter layout for per-client/project repos
├── scripts/
│   ├── check_front_matter.py                   # Validates 5-field YAML front matter (stdlib only)
│   └── check_repo_health.py                    # Checks overdue reviews, back-links & index links
└── .github/
    └── workflows/
        └── check.yml                           # GitHub Actions CI
```

---

## Scaling Later: Internal vs. Per-Project / Client Repos

Start with **one** private repository for your own company or practice (`tier: fleet`).

When you manage multiple clients, products, or separate AI agents that should not see each other's data:

1. Keep this repo as your **internal company repo** (`tier: fleet`) for shared rules, company decisions, and templates.
2. Create a separate private repository for each client (`tier: client`) or standalone product (`tier: product`) using the starter layout in [`templates/client-repo/`](templates/client-repo/).
3. Give each project's AI agent access only to its own repository (plus read access to shared rules if needed).

---

## Running Checks Locally

Both scripts use only the Python 3 standard library (no `pip install` required):

```bash
python3 scripts/check_front_matter.py
python3 scripts/check_repo_health.py
```

To report overdue reviews as warnings instead of failing exit code:

```bash
python3 scripts/check_repo_health.py --warn-overdue
```

---

## License

MIT — see [LICENSE](LICENSE).
