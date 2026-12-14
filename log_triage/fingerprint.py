import re

from log_triage.models import ErrorLine, Fingerprint


_RULES = [
    (re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(\.\d+)?Z?"), "<TIMESTAMP>"),
    (re.compile(r"\b[0-9a-f]{8,}\b"), "<HEX_ID>"),
    (re.compile(r"\d+"), "<NUM>")]


# Replaces timestamp, hex IDs, and any remaining numbers w/placeholders
def normalize(line: str) -> str:
    # Masking MUST happen in order (datetime, hex, then remaining numbers)
    for pattern, mask in _RULES:
        line = pattern.sub(mask, line)
    return line


def fingerprint(errors: list[ErrorLine]) -> list[Fingerprint]:
    groups: dict[tuple[str, str], Fingerprint] = {}
    for error in errors:
        pattern = normalize(error.line)
        key = (error.container, pattern)
        if key in groups:
            groups[key].count += 1
        else:
            groups[key] = Fingerprint(error.container, pattern, error.line, 1)
    return list(groups.values())
