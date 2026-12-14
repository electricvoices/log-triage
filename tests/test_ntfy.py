from log_triage import ntfy


def test_format_alert():
    errors = [("postgres", "line one"), ("alertmanager", "line two")]
    assert ntfy.format_alert(errors) == "New log errors: 2\npostgres: line one\nalertmanager: line two"
