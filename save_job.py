#!/usr/bin/env python3
"""
save_job.py — Automate saving job descriptions to this GitHub repo.

Usage:
  # From a URL (scrapes the page):
  python save_job.py --url "https://example.com/job-posting"

  # From clipboard / stdin (paste raw text, then Ctrl+D):
  python save_job.py --text

  # Non-interactive with piped input:
  cat job.txt | python save_job.py --text

Requirements:
  pip install requests beautifulsoup4
"""

import argparse
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

REPO_DIR = Path(__file__).parent.resolve()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def slugify(text: str) -> str:
    text = text.strip().replace(" ", "_")
    text = re.sub(r"[^\w\-]", "", text)
    return text[:80]


def fetch_url(url: str) -> str:
    try:
        import requests
        from bs4 import BeautifulSoup
    except ImportError:
        sys.exit(
            "Missing dependencies. Run:  pip install requests beautifulsoup4"
        )

    headers = {"User-Agent": "Mozilla/5.0 (compatible; job-saver/1.0)"}
    resp = requests.get(url, headers=headers, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    # Remove nav/footer noise
    for tag in soup(["nav", "footer", "header", "script", "style"]):
        tag.decompose()

    return soup.get_text(separator="\n", strip=True)


def read_stdin() -> str:
    print("Paste the job description below, then press Ctrl+D (or Ctrl+Z on Windows):")
    return sys.stdin.read()


def prompt(label: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{label}{suffix}: ").strip()
    return value or default


def build_markdown(title: str, company: str, location: str, url: str, body: str) -> str:
    today = date.today().isoformat()
    url_line = f"**URL:** {url}  \n" if url else ""
    return f"""# {title} – {company}
**Company:** {company}
**Location:** {location}
{url_line}**Saved:** {today}

---

{body.strip()}
"""


def save_and_commit(filepath: Path, message: str) -> None:
    subprocess.run(["git", "-C", str(REPO_DIR), "add", str(filepath)], check=True)
    subprocess.run(["git", "-C", str(REPO_DIR), "commit", "-m", message], check=True)
    print(f"\nCommitted: {message}")

    push = input("Push to GitHub now? [Y/n]: ").strip().lower()
    if push in ("", "y", "yes"):
        branch = subprocess.check_output(
            ["git", "-C", str(REPO_DIR), "rev-parse", "--abbrev-ref", "HEAD"],
            text=True,
        ).strip()
        subprocess.run(
            ["git", "-C", str(REPO_DIR), "push", "-u", "origin", branch], check=True
        )
        print("Pushed.")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Save a job description as Markdown.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--url", help="URL of the job posting to scrape")
    group.add_argument(
        "--text", action="store_true", help="Read raw text from stdin"
    )
    parser.add_argument("--no-commit", action="store_true", help="Skip git commit/push")
    args = parser.parse_args()

    # --- Collect raw body ---
    raw_body = ""
    source_url = ""

    if args.url:
        source_url = args.url
        print(f"Fetching {args.url} …")
        raw_body = fetch_url(args.url)
        print(f"Fetched {len(raw_body)} characters.\n")
    elif args.text:
        raw_body = read_stdin()
    else:
        # Interactive: ask user
        choice = input("Source — (u) URL  or  (t) paste text? [u/t]: ").strip().lower()
        if choice == "u":
            source_url = input("Job posting URL: ").strip()
            print(f"Fetching {source_url} …")
            raw_body = fetch_url(source_url)
            print(f"Fetched {len(raw_body)} characters.\n")
        else:
            raw_body = read_stdin()

    # --- Collect metadata ---
    print()
    title    = prompt("Job title (e.g. Senior Data Analyst)")
    company  = prompt("Company name")
    location = prompt("Location", "Remote")

    filename = slugify(f"{company}_{title}") + ".md"
    filepath = REPO_DIR / filename

    if filepath.exists():
        overwrite = input(f"{filename} already exists. Overwrite? [y/N]: ").strip().lower()
        if overwrite not in ("y", "yes"):
            sys.exit("Aborted.")

    # --- Build and write ---
    content = build_markdown(title, company, location, source_url, raw_body)
    filepath.write_text(content, encoding="utf-8")
    print(f"\nSaved → {filepath}")

    # --- Commit ---
    if not args.no_commit:
        commit_msg = f"Add {company} {title}"
        save_and_commit(filepath, commit_msg)


if __name__ == "__main__":
    main()
