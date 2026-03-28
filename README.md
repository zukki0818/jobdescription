# Job Descriptions

A personal archive of job postings saved as Markdown files.

## Automate with `save_job.py`

### Setup (one-time)

```bash
pip install requests beautifulsoup4
```

### Usage

**From a URL** (scrapes the page automatically):
```bash
python save_job.py --url "https://example.com/careers/job-123"
```

**From pasted text** (paste raw text, then Ctrl+D):
```bash
python save_job.py --text
```

**Interactive** (asks which mode to use):
```bash
python save_job.py
```

The script will prompt you for:
- Job title
- Company name
- Location

Then it saves a formatted `.md` file, commits it, and optionally pushes to GitHub.

### Skip the commit/push

```bash
python save_job.py --url "..." --no-commit
```

---

## Manual workflow

1. Create a `.md` file named `Company_JobTitle.md`
2. `git add`, `git commit -m "Add Company JobTitle"`, `git push`
