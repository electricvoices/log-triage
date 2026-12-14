import pytest

import log_triage.fingerprint as fp
import log_triage.models as mo


@pytest.mark.parametrize("line, expected", [
    ('time=2026-12-11T23:18:08.220Z level=ERROR source=maintenance.go:84 msg="Running maintenance failed" component=silences err="open /alertmanager/silences.723c4936cd54437a: permission denied"', 'time=<TIMESTAMP> level=ERROR source=maintenance.go:<NUM> msg="Running maintenance failed" component=silences err="open /alertmanager/silences.<HEX_ID>: permission denied"'),
    ('time=2026-12-11T23:48:08.220Z level=ERROR source=maintenance.go:84 msg="Running maintenance failed" component=silences err="open /alertmanager/silences.69c26f13656ddfcb: permission denied"', 'time=<TIMESTAMP> level=ERROR source=maintenance.go:<NUM> msg="Running maintenance failed" component=silences err="open /alertmanager/silences.<HEX_ID>: permission denied"')], ids=["silence_1", "silence_2"])
def test_normalize_same_error(line, expected):
    assert fp.normalize(line) == expected


def test_fingerprint_counts():
    errors = [
        mo.ErrorLine(container="alertmanager", line='time=2026-12-11T23:18:08.220Z level=ERROR source=maintenance.go:84 msg="Running maintenance failed" component=silences err="open /alertmanager/silences.723c4936cd54437a: permission denied"'),
        mo.ErrorLine(container="alertmanager", line='time=2026-12-11T23:48:08.220Z level=ERROR source=maintenance.go:84 msg="Running maintenance failed" component=silences err="open /alertmanager/silences.69c26f13656ddfcb: permission denied"'),
        mo.ErrorLine(container="alertmanager", line='time=2026-12-11T23:48:08.220Z level=ERROR source=nflog.go:440 msg="Running maintenance failed" component=nflog err="open /alertmanager/nflog.2e23b46f3aba4016: permission denied"')]
    assert [f.count for f in fp.fingerprint(errors)] == [2, 1]
