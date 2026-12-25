#!/usr/bin/env python
"""Add publications from your Google Scholar profile to _bibliography/papers.bib.

- Papers on Scholar that are missing from papers.bib are added at the top.
- Papers already in papers.bib get a google_scholar_id field, so the site can
  show their citation counts.

Run from the repository root. Use --dry-run to only print what would change.
"""

import difflib
import os
import re
import sys
import yaml
from scholarly import scholarly

SOCIALS_FILE: str = "_data/socials.yml"
BIB_FILE: str = "_bibliography/papers.bib"

HEADER_RE = re.compile(r"@\w+\s*\{\s*([^,\s]+)\s*,")
TITLE_RE = re.compile(r"\btitle\s*=\s*\{(.*?)\}\s*[,}]", re.IGNORECASE | re.DOTALL)
SCHOLAR_ID_RE = re.compile(r"google_scholar_id\s*=\s*\{([^}]*)\}", re.IGNORECASE)


def load_scholar_user_id() -> str:
    """Load the Google Scholar user ID from _data/socials.yml."""
    if not os.path.exists(SOCIALS_FILE):
        print(f"{SOCIALS_FILE} not found. Run this script from the repository root.")
        sys.exit(1)
    with open(SOCIALS_FILE, "r", encoding="utf-8") as f:
        scholar_user_id = (yaml.safe_load(f) or {}).get("scholar_userid")
    if not scholar_user_id:
        print(f"No 'scholar_userid' found in {SOCIALS_FILE}.")
        sys.exit(1)
    return scholar_user_id


def normalize_title(title: str) -> str:
    """Lowercase and strip everything except letters and digits."""
    return re.sub(r"[^a-z0-9]", "", title.lower())


def parse_entries(text: str) -> list:
    """Return the entries in the bib file as dicts with key, header end, title and scholar ID."""
    headers = list(HEADER_RE.finditer(text))
    entries = []
    for i, header in enumerate(headers):
        end = headers[i + 1].start() if i + 1 < len(headers) else len(text)
        body = text[header.start() : end]
        title_match = TITLE_RE.search(body)
        scholar_id_match = SCHOLAR_ID_RE.search(body)
        entries.append(
            {
                "key": header.group(1),
                "header_end": header.end(),
                "title": normalize_title(title_match.group(1)) if title_match else "",
                "scholar_id": scholar_id_match.group(1).strip() if scholar_id_match else None,
            }
        )
    return entries


def find_entry(entries: list, scholar_id: str, title: str):
    """Find the bib entry matching a Scholar publication by ID, then by (fuzzy) title."""
    for entry in entries:
        if entry["scholar_id"] == scholar_id:
            return entry
    for entry in entries:
        if entry["title"] and (
            entry["title"] == title
            or difflib.SequenceMatcher(None, entry["title"], title).ratio() > 0.9
        ):
            return entry
    return None


def unique_key(key: str, existing_keys: set) -> str:
    """Append a, b, c, ... to a citation key until it is unique."""
    candidate = key
    suffix = ord("a")
    while candidate in existing_keys:
        candidate = f"{key}{chr(suffix)}"
        suffix += 1
    return candidate


def make_bibtex(bib: dict, scholar_id: str, existing_keys: set) -> str:
    """Build a BibTeX entry from Scholar's publication fields.

    scholarly.bibtex() is broken for profile publications, so the entry is built here.
    """
    if bib.get("journal"):
        entry_type, venue_field, venue = "article", "journal", bib["journal"]
    elif bib.get("conference"):
        entry_type, venue_field, venue = "inproceedings", "booktitle", bib["conference"]
    else:
        entry_type, venue_field, venue = "misc", None, None

    # Scholar sometimes leaves out the year; fall back to one in the venue text or title
    year = bib.get("pub_year")
    if not year:
        year_match = re.search(r"\b(?:19|20)\d{2}\b", f"{bib.get('citation', '')} {bib['title']}")
        year = year_match.group(0) if year_match else ""

    first_author = bib.get("author", "").split(" and ")[0].split()
    last_name = re.sub(r"[^a-z]", "", first_author[-1].lower()) if first_author else "unknown"
    first_word = re.sub(r"[^a-z0-9]", "", bib["title"].split()[0].lower())
    key = unique_key(f"{last_name}{year}{first_word}", existing_keys)
    existing_keys.add(key)

    fields = [("title", bib["title"]), ("author", bib.get("author"))]
    if venue_field:
        fields.append((venue_field, venue))
    for name in ("volume", "number", "pages", "publisher"):
        fields.append((name, bib.get(name)))
    fields.append(("year", year))
    fields.append(("google_scholar_id", scholar_id))

    lines = [f"  {name}={{{value}}}," for name, value in fields if value]
    return f"@{entry_type}{{{key},\n" + "\n".join(lines) + "\n}"


def sync_papers(dry_run: bool) -> None:
    scholar_user_id = load_scholar_user_id()
    print(f"Fetching publications for Google Scholar ID: {scholar_user_id}")

    with open(BIB_FILE, "r", encoding="utf-8") as f:
        text = f.read()
    entries = parse_entries(text)
    existing_keys = {entry["key"] for entry in entries}

    scholarly.set_timeout(15)
    scholarly.set_retries(3)
    try:
        author = scholarly.search_author_id(scholar_user_id)
        author = scholarly.fill(author, sections=["publications"])
    except Exception as e:
        print(
            f"Error fetching your Scholar profile: {e}. "
            "Google may be blocking requests right now; try again later or from another network."
        )
        sys.exit(1)

    id_inserts = []  # (position in text, text to insert) for existing entries
    new_entries = []
    for pub in author.get("publications", []):
        full_id = pub.get("author_pub_id") or ""
        scholar_id = full_id.split(":", 1)[-1]
        title = pub.get("bib", {}).get("title", "")
        if not scholar_id or not title:
            continue

        entry = find_entry(entries, scholar_id, normalize_title(title))
        if entry:
            if entry["scholar_id"] is None:
                print(f"Linking:  {entry['key']} -> {scholar_id}  ({title})")
                id_inserts.append((entry["header_end"], f" google_scholar_id={{{scholar_id}}},"))
                entry["scholar_id"] = scholar_id
            continue

        print(f"New:      {title}")
        if dry_run:
            continue
        try:
            bib = scholarly.fill(pub)["bib"]
        except Exception as e:
            print(f"  Could not fetch details for '{title}': {e}. Skipping.")
            continue
        new_entries.append(make_bibtex(bib, scholar_id, existing_keys))

    if not id_inserts and not new_entries:
        print("papers.bib is already up to date.")
        return
    if dry_run:
        print("Dry run: papers.bib was not changed.")
        return

    for position, insert in sorted(id_inserts, reverse=True):
        text = text[:position] + insert + text[position:]
    if new_entries:
        text = "\n\n".join(new_entries) + "\n\n" + text.lstrip()

    with open(BIB_FILE, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Updated {BIB_FILE}: {len(new_entries)} new, {len(id_inserts)} linked.")


if __name__ == "__main__":
    sync_papers(dry_run="--dry-run" in sys.argv)
