# Incident Analytics Utility

A CLI tool that parses production log files, extracts incident data using regex, stores it in SQLite, and generates analytics reports.

## Features

- **Regex Log Parsing** — Named capture groups extract timestamp, level, endpoint, status, response time
- **SQLite Storage** — Zero-configuration database, indexed for fast queries
- **Analytics** — Top failing endpoints, daily error trends, p95 response times, status breakdowns
- **Dual Output** — Human-readable text or JSON for programmatic use

## Tech Stack

Python 3.11 | regex | SQLite | dataclasses

## Quick Start

```bash
# No external dependencies needed for core functionality
pip install pytest  # only for tests

# Analyze a log file
python main.py --file sample_logs/production.log

# JSON output
python main.py --file sample_logs/production.log --output json

# Run tests
pytest tests/ -v
```

## Sample Output

```
============================================================
  INCIDENT ANALYTICS REPORT
============================================================

Total log entries: 25

--- TOP FAILING ENDPOINTS ---
  /api/v1/webhooks              Errors: 2/4 (50.0%)  p95: 15023ms
  /api/v1/customers             Errors: 3/7 (42.86%)  p95: 4500ms

--- DAILY TRENDS ---
  2024-01-15  Errors: 5/15 (33.33%) ################
  2024-01-16  Errors: 3/10 (30.0%)  ###############
```
