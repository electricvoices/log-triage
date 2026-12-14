import re
import subprocess

from concurrent.futures import ThreadPoolExecutor

from log_triage.models import ErrorLine, LogLevel


_MAPPING = {
    "ERROR": LogLevel.ERROR, "ERR": LogLevel.ERROR,
    "WRN": LogLevel.WARNING, "WARN": LogLevel.WARNING, "WARNING": LogLevel.WARNING,
    "INFO": LogLevel.INFO, "INF": LogLevel.INFO,
    "FATAL": LogLevel.FATAL, "NONE": LogLevel.NONE}

_PATTERNS = [
    re.compile(r"level=(\S+)", re.IGNORECASE),
    re.compile(r"\b(ERROR|FATAL|WARNING):"),
    re.compile(r"\b(ERR|WRN|WARN|INF)\b")]


# 1: Grabs a list of names for each container
def container_names() -> list[str]:
    proc = subprocess.run(
        args=["docker", "ps", "--format", "{{.Names}}"],
        capture_output=True, text=True, timeout=10, encoding="utf-8")
    proc.check_returncode()
    return sorted(proc.stdout.splitlines())


# 2: Fetches the docker logs for a specific container within an amount of time
def fetch_recent_logs(container: str, since: str = "1h") -> list[str]:
    proc = subprocess.run(
        args=["docker", "logs", container, "--since", since],
        stderr=subprocess.STDOUT, stdout=subprocess.PIPE,
        text=True, timeout=10, encoding="utf-8")
    proc.check_returncode()
    return proc.stdout.splitlines()


# 3: Matches the value of the log level & transforms to LogLevel
def log_level_match(line: str) -> LogLevel:
    for pattern in _PATTERNS:
        if match := pattern.search(line):
            raw = match.group(1).upper()
            return _MAPPING.get(raw, LogLevel.NONE)
    return LogLevel.NONE


# 4: Using container_names(), grabs every container's log lines simultaneously (Keeps both ERROR & FATAL)
def collect_errors() -> list[ErrorLine]:
    names = container_names()
    # Using ThreadPoolExecutor w/8 workers at a time
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = pool.map(fetch_recent_logs, names)
    errors: list[ErrorLine] = []
    for name, lines in zip(names, results):
        for line in lines:
            if log_level_match(line) in (LogLevel.ERROR, LogLevel.FATAL):
                errors.append(ErrorLine(name, line))
    return errors
