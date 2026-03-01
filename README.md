# Pix Archive

Python scripts to collect Pixiv artwork IDs and check Wayback Machine snapshots.

## Project Structure

- `scripts/collect_data.py`: main data collection and snapshot checking script.
- `scripts/dump.py`: helper script for CDX dump checks.
- `tests/test.py`: test placeholder.
- `output/`: generated output files.

## Setup

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

## Run

```bash
python scripts/collect_data.py
python scripts/dump.py
```
