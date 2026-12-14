import pytest


from log_triage import collect
from log_triage.models import ErrorLine, LogLevel


# --- fake log data for what docker "would" return ---
ERR_LINE = 'time=2026-12-09T23:24:21.678Z level=ERROR msg="Running maintenance failed"'
INFO_LINE = 'level=info msg="flag evaluation succeeded" flag="{ErrorCode: ErrorMessage:}"'
FAKE_LOGS = {"alertmanager": [ERR_LINE, INFO_LINE], "grafana": [INFO_LINE]}


@pytest.mark.parametrize("line, expected", [
    ('logger=plugins.update.checker t=2026-12-09T17:13:23.377945826-06:00 level=info '
    'msg="flag evaluation succeeded" flag="{Value:false ErrorCode: ErrorMessage:}"',
    LogLevel.INFO),
    ('time=2026-12-09T23:24:21.678Z level=ERROR source=nflog.go:440 '
    'msg="Running maintenance failed" component=nflog '
    'err="open /alertmanager/nflog.1b88137e8879ff2e: permission denied"',
    LogLevel.ERROR),
    ('2026-12-10 13:45:45.977 CST [48417] ERROR:  schema "fp_t" does not exist',
    LogLevel.ERROR),
    ('2026-12-10T03:50:58Z ERR failed to serve incoming request '
    'error="Error shutting down control stream: rpc: connection closed"',
    LogLevel.ERROR),
    ('2026-12-10T03:50:58Z WRN Serve tunnel error '
    'error="connection with edge closed" connIndex=2',
    LogLevel.WARNING),
    ('22:02:41 [MAINT] nginx-error.log size BEFORE: 0',
    LogLevel.NONE),
    ('netalertx: [PIHOLEAPI] Unexpected auth error: 400 Client Error: ...',
    LogLevel.NONE),
    ('level=warn ts=2026-12-09T09:01:34Z caller=logging.go:144 msg="POST /loki/api/v1/push (500)"', LogLevel.WARNING)],
    ids=["grafana", "alertmanager", "postgres", "cloudflared-err", "cloudflared-wrn", "netalertx", "netalertx-err", "loki-grafana-chk"])
def test_log_level_match(line, expected):
    assert collect.log_level_match(line) == expected


def test_collect_errors_keeps_only_errors(monkeypatch):
    def fake_container_names() -> list[str]:
        return ["alertmanager", "grafana"]
    def fake_fetch_recent_logs(container: str, since: str = "1h") -> list[str]:
        return FAKE_LOGS[container]
    monkeypatch.setattr(collect, "container_names", fake_container_names)
    monkeypatch.setattr(collect, "fetch_recent_logs", fake_fetch_recent_logs)
    assert collect.collect_errors() == [ErrorLine("alertmanager", ERR_LINE)]
