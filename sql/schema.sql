-- Table build & check if exists
-- database: log_triage

-- Table #1: fingerprints
CREATE TABLE IF NOT EXISTS fingerprints (
    print_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    container TEXT NOT NULL,
    pattern TEXT NOT NULL,
    example TEXT,
    first_seen TIMESTAMPTZ NOT NULL,
    last_seen TIMESTAMPTZ NOT NULL,
    CONSTRAINT container_pattern_key UNIQUE (container, pattern));

-- Table #2: occurrences
CREATE TABLE IF NOT EXISTS occurrences (
    print_id INT NOT NULL REFERENCES fingerprints(print_id),
    hour TIMESTAMPTZ NOT NULL,
    count INT NOT NULL,
    CONSTRAINT printid_hour_key UNIQUE (print_id, hour));

