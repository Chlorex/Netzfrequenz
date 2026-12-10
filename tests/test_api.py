"""Validate the external XML contract without network requests."""

from datetime import UTC, datetime, timedelta

import pytest

from custom_components.netzfrequenz.api import InvalidData, parse_measurement

NOW = datetime(2026, 12, 10, 12, tzinfo=UTC)


def xml(value="50.009", timestamp=None):
    return f"<r><f>{value}</f><z>{(timestamp or NOW).isoformat()}</z></r>"


def test_valid_measurement():
    result = parse_measurement(xml(), NOW, 3)
    assert result.frequency == 50.009
    assert result.timestamp == NOW


@pytest.mark.parametrize(
    "payload",
    [
        "broken",
        "<r/>",
        "<other><f>50</f></other>",
        xml("nan"),
        xml("inf"),
        xml("-1"),
        xml("0"),
        "<r><f>50</f><z>2026-12-10T12:00:00</z></r>",
        xml(timestamp=NOW - timedelta(seconds=31)),
        xml(timestamp=NOW + timedelta(seconds=31)),
        '<!DOCTYPE r [<!ENTITY x "50">]><r><f>&x;</f></r>',
    ],
)
def test_invalid_measurement(payload):
    with pytest.raises(InvalidData):
        parse_measurement(payload, NOW, 3)


def test_staleness_scales_with_interval():
    parse_measurement(xml(timestamp=NOW - timedelta(seconds=120)), NOW, 60)
    with pytest.raises(InvalidData):
        parse_measurement(xml(timestamp=NOW - timedelta(seconds=121)), NOW, 60)
