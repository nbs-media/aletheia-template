#!/usr/bin/env python3
"""Aletheia front-matter validator (Python 3 stdlib only).

Checks every Markdown note in the repository (skipping README.md, LICENSE,
.git/, and .github/) for valid YAML front matter containing:
  - owner
  - last_reviewed (YYYY-MM-DD)
  - review_every (<n>d, e.g. 90d)
  - source
  - tier (fleet | client | product | owner)

Folder-specific required fields (README.md and index.md exempt):
  - sources/*.md -> source_date (YYYY-MM-DD or UNVERIFIED), source_link, said_by
  - people/*.md  -> person, org, role, email

Usage:
  python3 scripts/check_front_matter.py [repo_root] [--expect-tier TIER]
"""
import datetime
import pathlib
import re
import sys

REQUIRED_FIELDS = ("owner", "last_reviewed", "review_every", "source", "tier")
VALID_TIERS = {"fleet", "client", "product", "owner"}
SOURCE_REQUIRED = ("source_date", "source_link", "said_by")
PEOPLE_REQUIRED = ("person", "org", "role", "email")
SKIP_DIRS = {".git", ".github"}
SKIP_FILES = {"README.md", "LICENSE", "LICENSE.md"}
REVIEW_RE = re.compile(r"^[1-9]\d*d$")


def _unquote(val: str) -> str:
    val = val.strip()
    if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
        return val[1:-1].strip()
    return val


def parse_front_matter(text: str):
    """Parse simple YAML front matter using only the Python standard library."""
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return None, "missing YAML front matter block (--- ... ---)"
    data = {}
    current_list_key = None
    for raw_line in m.group(1).splitlines():
        line = raw_line.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if re.match(r"^\s+-\s+", line):
            if current_list_key is None:
                return None, f"unexpected list item without parent key: {line.strip()}"
            item = _unquote(re.sub(r"^\s+-\s+", "", line, count=1))
            data[current_list_key].append(item)
            continue
        if ":" not in line:
            return None, f"invalid front-matter line: {line}"
        key, raw_val = line.split(":", 1)
        key = key.strip()
        val = raw_val.strip()
        if not key:
            return None, f"empty key in front-matter line: {line}"
        if val == "":
            data[key] = []
            current_list_key = key
        elif val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            data[key] = [_unquote(x) for x in inner.split(",") if x.strip()] if inner else []
            current_list_key = None
        else:
            data[key] = _unquote(val)
            current_list_key = None
    return data, None


def _is_blank(v) -> bool:
    if v is None:
        return True
    if isinstance(v, str):
        return not v.strip()
    if isinstance(v, list):
        return len(v) == 0
    return False


def validate_file(path: pathlib.Path, root: pathlib.Path, expect_tier: str | None = None) -> list[str]:
    rel = path.relative_to(root).as_posix()
    fm, parse_err = parse_front_matter(path.read_text(encoding="utf-8"))
    if parse_err:
        return [f"{rel}: {parse_err}"]

    errs: list[str] = []
    for field in REQUIRED_FIELDS:
        if _is_blank(fm.get(field)):
            errs.append(f"{rel}: missing required field '{field}'")

    lr = fm.get("last_reviewed")
    if isinstance(lr, str) and lr.strip():
        try:
            datetime.date.fromisoformat(lr.strip())
        except ValueError:
            errs.append(f"{rel}: last_reviewed '{lr}' must be YYYY-MM-DD")

    re_val = fm.get("review_every")
    if isinstance(re_val, str) and re_val.strip():
        if not REVIEW_RE.match(re_val.strip()):
            errs.append(f"{rel}: review_every '{re_val}' must match '<n>d' (e.g. 90d)")

    tier = fm.get("tier")
    if isinstance(tier, str) and tier.strip():
        if tier not in VALID_TIERS:
            errs.append(f"{rel}: tier '{tier}' must be one of {sorted(VALID_TIERS)}")
        elif expect_tier and tier != expect_tier:
            errs.append(f"{rel}: tier '{tier}' does not match expected '{expect_tier}'")

    parent_name = path.parent.name if path.parent != root else ""
    exempt = path.name in ("README.md", "index.md")
    if parent_name == "sources" and not exempt:
        for field in SOURCE_REQUIRED:
            if _is_blank(fm.get(field)):
                errs.append(f"{rel}: sources/ note missing '{field}' (use UNVERIFIED if unknown)")
        sd = fm.get("source_date")
        if isinstance(sd, str) and sd.strip() and sd.strip() != "UNVERIFIED":
            try:
                datetime.date.fromisoformat(sd.strip())
            except ValueError:
                errs.append(f"{rel}: source_date '{sd}' must be YYYY-MM-DD or UNVERIFIED")

    if parent_name == "people" and not exempt:
        for field in PEOPLE_REQUIRED:
            if _is_blank(fm.get(field)):
                errs.append(f"{rel}: people/ note missing '{field}' (use UNVERIFIED if unknown)")

    related = fm.get("related")
    if related is not None and not (isinstance(related, list) and all(isinstance(x, str) and x.strip() for x in related)):
        errs.append(f"{rel}: 'related' must be a YAML list of repo-relative paths")

    return errs


def main() -> int:
    args = sys.argv[1:]
    expect_tier = None
    if "--expect-tier" in args:
        idx = args.index("--expect-tier")
        if idx + 1 >= len(args):
            print("error: --expect-tier requires a value", file=sys.stderr)
            return 2
        expect_tier = args[idx + 1]
        args = args[:idx] + args[idx + 2:]

    root = pathlib.Path(args[0] if args else ".").resolve()
    md_files = sorted(
        p for p in root.rglob("*.md")
        if not (SKIP_DIRS & set(p.relative_to(root).parts))
        and p.name not in SKIP_FILES
    )

    errors: list[str] = []
    for p in md_files:
        errors.extend(validate_file(p, root, expect_tier=expect_tier))

    if errors:
        print(f"FAIL: {len(errors)} front-matter error(s) across {len(md_files)} file(s):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(f"OK: {len(md_files)} Markdown note(s) passed front-matter check.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
