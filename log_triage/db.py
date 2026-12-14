import os

from datetime import datetime
from dotenv import load_dotenv
import psycopg

from log_triage.models import Fingerprint

load_dotenv(override=True)


def connect() -> psycopg.Connection:
    return psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", 5432),
        dbname=os.getenv("POSTGRES_DB", "log_triage"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"))


def save_fingerprints(conn: psycopg.Connection, fingerprints: list[Fingerprint]) -> list[tuple[int, int]]:
    pairs: list[tuple[int, int]] = []
    # UPSERT each Fingerprint into fingerprints, return (print_id, count) pairs
    with conn.cursor() as cursor:
        for fp in fingerprints:
            cursor.execute(
                """INSERT INTO fingerprints (container, pattern, example, first_seen, last_seen)
                VALUES (%s, %s, %s, NOW(), NOW()) ON CONFLICT (container, pattern)
                DO UPDATE SET last_seen = NOW() RETURNING print_id""", (fp.container, fp.pattern, fp.example))
            row = cursor.fetchone()
            assert row is not None
            pairs.append((row[0], fp.count))
    return pairs

def save_occurrences(conn: psycopg.Connection, pairs: list[tuple[int, int]]) -> None:
    # UPSERT each (print_id, count) into occurrences, hour = current hour truncated
    with conn.cursor() as cursor:
        cursor.executemany(
            """INSERT INTO occurrences (print_id, hour, count)
            VALUES (%s, DATE_TRUNC('hour', NOW()), %s)
            ON CONFLICT (print_id, hour) DO UPDATE SET count = EXCLUDED.count""", pairs)


def query_new(conn: psycopg.Connection) -> list[tuple[str, str]]:
    # SELECT (container, example) for fingerprints first_seen in this run
    with conn.cursor() as cursor:
        cursor.execute(
            """SELECT container, example
            FROM fingerprints
            WHERE first_seen = NOW()
            ORDER BY print_id""")
        rows = cursor.fetchall()
        return rows


# API endpoints
def noisiest(conn: psycopg.Connection, hours: int, limit: int) -> list[tuple[str, str, int]]:
    with conn.cursor() as cursor:
        cursor.execute(
            """SELECT f.container,
                LEFT(f.pattern, 60) AS pattern,
                SUM(o.count) AS total
            FROM fingerprints AS f
            JOIN occurrences AS o ON f.print_id = o.print_id
            WHERE o.hour > NOW() - %s * INTERVAL '1 hour'
            GROUP BY f.container, pattern
            ORDER BY total DESC LIMIT %s""", (hours, limit))
        rows = cursor.fetchall()
    return rows


def went_quiet(conn: psycopg.Connection) -> list[tuple[str, str, int]]:
    with conn.cursor() as cursor:
        cursor.execute(
            """SELECT f.container,
                LEFT(f.pattern, 60) AS pattern,
                SUM(o.count) AS yesterday_total
            FROM fingerprints AS f
            JOIN occurrences AS o ON f.print_id = o.print_id
            WHERE o.hour >= CURRENT_DATE - 1
                AND o.hour < CURRENT_DATE
                AND NOT EXISTS (
                    SELECT 1 FROM occurrences AS t
                    WHERE t.print_id = f.print_id
                        AND t.hour >= CURRENT_DATE)
            GROUP BY f.container, f.pattern
            ORDER BY yesterday_total DESC, f.container, pattern""")
        rows = cursor.fetchall()
    return rows


def new(conn: psycopg.Connection, hours: int) -> list[tuple[str, str, datetime]]:
    with conn.cursor() as cursor:
        cursor.execute(
            """SELECT container,
                LEFT(pattern, 60) AS pattern,
                first_seen
            FROM fingerprints
            WHERE first_seen > NOW() - %s * INTERVAL '1h'
            ORDER BY first_seen DESC""", (hours,))
        rows = cursor.fetchall()
    return rows


def hourly(conn: psycopg.Connection) -> list[tuple[str, datetime, int, int | None, int | None]]:
    with conn.cursor() as cursor:
        cursor.execute(
            """WITH hourly AS (
                SELECT f.container,
                    o.hour,
                    SUM(o.count) AS total
                FROM fingerprints AS f
                JOIN occurrences AS o ON f.print_id = o.print_id
                GROUP BY f.container, o.hour)
            SELECT container,
                hour,
                total,
                LAG(total) OVER (PARTITION BY container ORDER BY hour) AS prev_hour,
                total - LAG(total) OVER (PARTITION BY container ORDER BY hour) AS change
            FROM hourly
            ORDER BY container, hour""")
        rows = cursor.fetchall()
    return rows
