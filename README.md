# Log Triage Project for Docker Homelab

This project turns approximately 1,400 raw "error" log matches per day into a handful of distinct, real errors, and sends a push notification only when a never-before-seen one appears.

The goal of this project is to look for "*first time seen*" errors in each container's log history, not to pop off alerts for "**fingerprinted**" errors that have already been seen & logged. Error lines with no level marker are not counted as they are usually just maintenance-related or other things that are false positives. (***NetAlertX is an example where there is no structure for those entries***)

## Findings

(as of 2026-12-13, last 24 hours, 23 containers)

- **Noise vs signal:** a plain `grep -i error` matched **1,365** lines. Only **197** were real error-level lines, grouped into **9** distinct errors.
- **Biggest false positive:** Grafana produced **1,153** "error" matches and **0** real errors. They were `level=info` lines containing the word `ErrorCode`.
- **Real recurring bug:** Alertmanager logs a permission-denied error on its silences/nflog maintenance every 15 minutes, a steady **8 per hour**.
- **Bursts that went quiet:** cloudflared had a burst of request errors at 23:00 that didn't return the next day.

## How It Works

### Pipeline

```text
docker logs (23 containers, in parallel)
    -> classify level
    -> fingerprint
    -> Postgres
    -> Ntfy push (new errors only)

Postgres -> SQL reports + JSON API
```

### Files

- `log_triage/collect.py` - pulls the last hour of logs from every container (ThreadPoolExecutor), keeps only ERROR/FATAL lines
- `log_triage/fingerprint.py` - masks timestamps, hex IDs, and numbers so repeats of one error group together
- `log_triage/models.py` - LogLevel enum, ErrorLine and Fingerprint dataclasses
- `log_triage/db.py` - upserts fingerprints + hourly counts, "new this run" query, report queries
- `log_triage/ntfy.py` - formats and sends the push
- `log_triage/cli.py` - the hourly job: collect -> fingerprint -> save -> alert
- `log_triage/api.py` - FastAPI endpoints serving the reports as JSON
- `log_triage/ledger.py` - records each run (start, finish, ok/error) in a run-history table
- `sql/schema.sql` - `fingerprints` and `occurrences`
- `sql/reports.sql` - noisiest, first seen in the last hour, hour-over-hour change, went quiet

## Why

- **Level markers, not keyword grep:** each line is classified by its real level (`level=error`, `ERROR:`, `ERR`). Lines with no level marker are not counted.
- **Fingerprints:** the same error 15 minutes apart differs only in timestamps and IDs. Masking those gives one pattern, e.g. `<TIMESTAMP> ... silences.<HEX_ID>: permission denied`.
- **UPSERT + RETURNING:** re-running never duplicates a fingerprint, and the insert hands back its id for the hourly counts table.
- **first_seen = NOW():** inside one transaction `NOW()` is fixed, so "inserted this run" is an equality check.
- **One commit per run:** a crash never leaves half-saved data, and the push is sent only after the commit.
- **connect() raises, callers decide:** the cron job crashes and gets logged; the API answers 503 and keeps serving.

## Setup

1. Create the database and tables:

    ```bash
    psql -U <user> -c "CREATE DATABASE log_triage;"
    psql -U <user> -d log_triage -f sql/schema.sql
    ```

2. Copy `.env.example` to `.env` and fill it in.
3. Install dependencies:

    ```bash
    pip install -r requirements.txt
    ```

4. Run once by hand, from the project root:

    ```bash
    python -m log_triage.cli
    ```

5. Schedule it hourly in crontab (one line):

    ```bash
    10 * * * * cd ~/log-triage && .venv/bin/python -m log_triage.cli >> cron.log 2>&1
    ```

The run ledger is optional: if its database isn't there, the run prints a warning and continues.

## API

```bash
uvicorn log_triage.api:app --port 8000
```

- `GET /noisiest` - top errors by total count
  - `hours`: 1-168, default 24
  - `limit`: 1-50, default 5
- `GET /new` - errors first seen recently
  - `hours`: 1-168, default 1
- `GET /hourly` - per-container hourly totals with change from the previous hour
- `GET /quiet` - errors seen yesterday but not today

Returns 422 on invalid parameters and 503 if Postgres is unreachable.

## Tests

```bash
python -m pytest tests/ -v
```

23 tests. `tests/test_db.py` runs against a real Postgres and rolls back every test, so it leaves no rows behind.

## Known Limitations

- Log formats without a level marker (e.g. Python tracebacks, `production.DEBUG:`-style lines) are ignored rather than classified.

## Tech Stack

- Python 3.13
- PostgreSQL 16
- psycopg 3
- Ntfy
- FastAPI
- Docker
