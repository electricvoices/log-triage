from typing import Iterator

from fastapi import Depends, FastAPI, HTTPException, Query
import psycopg

from log_triage.db import connect, hourly, new, noisiest, went_quiet
from log_triage import schemas


app = FastAPI()


def get_conn() -> Iterator[psycopg.Connection]:
    try:
        conn = connect()
    except psycopg.OperationalError:
        raise HTTPException(status_code=503, detail="database unavailable")
    with conn:
        yield conn


# API endpoint(s) to GET from
@app.get("/noisiest")
def get_noisiest(
    hours: int = Query(24, ge=1, le=168),
    limit: int = Query(5, ge=1, le=50),
    conn: psycopg.Connection = Depends(get_conn)) -> list[schemas.NoisyError]:
    return [
        schemas.NoisyError(container=container, pattern=pattern, total=total)
        for container, pattern, total in noisiest(conn, hours, limit)]


@app.get("/quiet")
def get_went_quiet(conn: psycopg.Connection = Depends(get_conn)) -> list[schemas.QuietError]:
    return [
        schemas.QuietError(container=container, pattern=pattern, yesterday_total=total)
        for container, pattern, total in went_quiet(conn)]


@app.get("/new")
def get_new(hours: int = Query(1, ge=1, le=168), conn: psycopg.Connection = Depends(get_conn)) -> list[schemas.NewError]:
    return [
        schemas.NewError(container=container, pattern=pattern, first_seen=first_seen)
        for container, pattern, first_seen in new(conn, hours)]


@app.get("/hourly")
def get_hourly(conn: psycopg.Connection = Depends(get_conn)) -> list[schemas.HourlyChange]:
    return [
        schemas.HourlyChange(container=container, hour=hour, total=total, prev_hour=prev_hour, change=change)
        for container, hour, total, prev_hour, change in hourly(conn)]
