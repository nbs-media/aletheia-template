#!/usr/bin/env python3
"""Aletheia repository health checker (Python 3 stdlib only).

Checks:
  1. Overdue reviews (last_reviewed + review_every < today)
  2. Bidirectional links between notes and sources/*.md
  3. Relative Markdown links resolve to existing files or folders

Usage:
  python3 scripts/check_repo_health.py [repo_root] [--warn-overdue]
"""
import datetime
import pathlib
import re
import sys

from check_front_matter import SKIP_DIRS, SKIP_FILES, parse_front_matter

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def _strip_anchor(target: str) -> str:
    return target.split("#", 1)[0].strip()


def _is_external(target: str) -> bool:
    return target.startswith(("http://", "https://", "mailto:", "#"))


def _resolve_link(from_file: pathlib.Path, target: str, root: pathlib.Path) -> pathlib.Path | None:
    clean = _strip_anchor(target)
    if not clean or _is_external(clean):
        return None
    candidate = (from_file.parent / clean).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        return None
    return candidate


def _extract_body_links(text: str) -> list[str]:
    body = re.sub(r"^---\r?\n.*?\r?\n---\r?\n", "", text, count=1, flags=re.S)
    body = re.sub(r"^\`\`\`.*?^\`\`\`", "", body, flags=re.M | re.S)
    body = re.sub(r"\`[^\`]+\`", "", body)
    return [m.group(1).strip() for m in LINK_RE.finditer(body)]


def main() -> int:
    args = sys.argv[1:]
    warn_overdue = "--warn-overdue" in args
    args = [a for a in args if a != "--warn-overdue"]

    root = pathlib.Path(args[0] if args else ".").resolve()
    today = datetime.date.today()

    md_files = sorted(
        p for p in root.rglob("*.md")
        if not (SKIP_DIRS & set(p.relative_to(root).parts))
        and p.name not in SKIP_FILES
    )

    overdue: list[str] = []
    errors: list[str] = []
    outgoing: dict[pathlib.Path, set[pathlib.Path]] = {}
    source_files: set[pathlib.Path] = set()

    for p in md_files:
        rel = p.relative_to(root).as_posix()
        text = p.read_text(encoding="utf-8")
        fm, parse_err = parse_front_matter(text)
        if parse_err or fm is None:
            errors.append(f"{rel}: cannot check health (invalid front matter)")
            continue

        lr = fm.get("last_reviewed", "")
        re_val = fm.get("review_every", "")
        if isinstance(lr, str) and isinstance(re_val, str) and re_val.endswith("d"):
            try:
                reviewed = datetime.date.fromisoformat(lr)
                days = int(re_val[:-1])
                due = reviewed + datetime.timedelta(days=days)
                if due < today:
                    overdue.append(f"{rel}: overdue (last_reviewed {lr}, review_every {re_val}, due {due})")
            except ValueError:
                pass

        if p.parent.name == "sources" and p.name not in ("README.md", "index.md"):
            source_files.add(p)

        targets: set[pathlib.Path] = set()
        for raw_link in _extract_body_links(text):
            resolved = _resolve_link(p, raw_link, root)
            if resolved is not None:
                targets.add(resolved)
                if not resolved.exists():
                    errors.append(f"{rel}: broken link '{raw_link}'")

        related = fm.get("related")
        if isinstance(related, list):
            for item in related:
                cand = (p.parent / item).resolve()
                if not cand.exists():
                    cand = (root / item).resolve()
                if cand.exists():
                    targets.add(cand)
                else:
                    errors.append(f"{rel}: broken related path '{item}'")

        outgoing[p] = targets

    for note, targets in outgoing.items():
        if note in source_files:
            continue
        for target in targets:
            if target in source_files:
                back_targets = outgoing.get(target, set())
                if note not in back_targets:
                    errors.append(
                        f"{target.relative_to(root).as_posix()}: cited by "
                        f"{note.relative_to(root).as_posix()} but missing back-link"
                    )

    for src in sorted(source_files):
        cited_by_any = any(src in targets for n, targets in outgoing.items() if n != src)
        if not cited_by_any:
            errors.append(f"{src.relative_to(root).as_posix()}: orphan source note (not cited by any note)")

    if overdue:
        header = "WARN" if warn_overdue else "FAIL"
        stream = sys.stdout if warn_overdue else sys.stderr
        print(f"{header}: {len(overdue)} overdue review(s):", file=stream)
        for o in overdue:
            print(f"  - {o}", file=stream)
        if not warn_overdue:
            errors.extend(overdue)

    if errors:
        print(f"FAIL: {len(errors)} repo health issue(s) found.", file=sys.stderr)
        for e in errors:
            if e not in overdue:
                print(f"  - {e}", file=sys.stderr)
        return 1

    print(
        f"OK: {len(md_files)} note(s) checked, {len(source_files)} source(s) verified "
        f"for bidirectional links, {len(overdue)} overdue."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
