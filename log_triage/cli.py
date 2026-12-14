import os

from dotenv import load_dotenv
import psycopg

from log_triage.collect import collect_errors
from log_triage import db
from log_triage.fingerprint import fingerprint
from log_triage.ledger import RunRecorder
from log_triage.ntfy import format_alert, send_alert

load_dotenv(override=True)


def main() -> None:
    # 1. Collect errors -> [ErrorLine, ErrorLine, ...]  (e.g. 8)
    errors = collect_errors()
    # 2. Turn errors into class Fingerprints -> [Fingerprint, Fingerprint]  (e.g. 2)
    fps = fingerprint(errors)
    # 3. Start a "with psycopg.connect as conn" self-committing window
    with db.connect() as conn:
        # 4. save_fingerprints & save_occurrences, then query_new
        pairs = db.save_fingerprints(conn, fps)
        db.save_occurrences(conn, pairs)
        new = db.query_new(conn)
    # 4b. Ntfy alert if new is NOT empty
    if new:
        send_alert(format_alert(new))
    # 5. Summary
    print(f"{len(errors)} error lines -> {len(fps)} fingerprints, {len(new)} new")



if __name__ == "__main__":
    with RunRecorder("log_triage"):
        main()
