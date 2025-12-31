# ops-automation-pack

Small automation scripts (Python)

## Setup (fresh clone)
1) Install pyenv + Python 3.12.7 (or any Python 3.12+)
2) Create venv:
   python -m venv .venv
3) Activate:
   source .venv/bin/activate

## Run
Scripts will live in /scripts

## Script: organize_downloads.py

### What it does
Organizes files into folders by file type.
Safe mode by default: it only prints actions (dry-run).

### Dry-run (safe)
python scripts/organize_downloads.py

### Apply (moves files)
python scripts/organize_downloads.py --apply

### Custom folders
python scripts/organize_downloads.py --source sample_downloads --dest sample_sorted
python scripts/organize_downloads.py --source sample_downloads --dest sample_sorted --apply

### Example output (dry-run)
DRY-RUN: a.pdf  ->  Documents/a.pdf
DRY-RUN: b.jpg  ->  Images/b.jpg

