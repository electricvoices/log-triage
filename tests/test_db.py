import os

from dotenv import load_dotenv
import psycopg
import pytest

from log_triage import db
from log_triage.models import Fingerprint

load_dotenv(override=True)

_FP = Fingerprint("test-ctr", "boom <NUM>", "boom-5", 4)


@pytest.fixture
def conn():
    conn = psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", 5432),
        dbname=os.getenv("POSTGRES_DB", "log_triage"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"))
    yield conn
    conn.rollback()
    conn.close()


def test_save_fingerprint_returns_count(conn):
    pairs = db.save_fingerprints(conn, [_FP])
    assert len(pairs) == 1
    assert pairs[0][1] == 4


def test_save_fingerprints_twice_same_id(conn):
    first = db.save_fingerprints(conn, [_FP])
    second = db.save_fingerprints(conn, [_FP])
    assert first == second


def test_save_fingerprints_twice_one_row(conn):
    db.save_fingerprints(conn, [_FP])
    db.save_fingerprints(conn, [_FP])
    row = conn.execute(
        "SELECT COUNT(*) FROM fingerprints WHERE container = 'test-ctr'").fetchone()
    assert row is not None
    assert row[0] == 1


def test_save_occurrences_one_row(conn):
    pairs = db.save_fingerprints(conn, [_FP])
    db.save_occurrences(conn, pairs)
    db.save_occurrences(conn, pairs)
    row = conn.execute(
        "SELECT COUNT(*) FROM occurrences WHERE print_id = %s", (pairs[0][0],)).fetchone()
    assert row is not None
    assert row[0] == 1


def test_save_occurrences_replaces_count(conn):
    pairs = db.save_fingerprints(conn, [_FP])
    print_id = pairs[0][0]
    db.save_occurrences(conn, pairs)
    db.save_occurrences(conn, [(print_id, 9)])
    row = conn.execute(
        "SELECT count FROM occurrences WHERE print_id = %s", (print_id,)).fetchone()
    assert row is not None
    assert row[0] == 9


def test_query_new_empty_when_nothing_saved(conn):
    assert db.query_new(conn) == []


def test_query_new_finds_saved(conn):
    db.save_fingerprints(conn, [_FP])
    assert db.query_new(conn) == [("test-ctr", "boom-5")]
