import pytest
from health_reporter import parse_alarms_xml


@pytest.mark.unit
def test_parse_valid_xml(sample_alarm_xml):
    result = parse_alarms_xml(sample_alarm_xml)
    assert len(result) == 1
    assert result[0]["alarm_id"] == "LINK-DOWN"
    assert result[0]["severity"] == "Critical"


@pytest.mark.unit
def test_parse_malformed_xml():
    with pytest.raises(Exception):
        parse_alarms_xml("<alarms><broken>")