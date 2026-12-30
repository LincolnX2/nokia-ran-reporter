import csv
import json
import os
import pytest
from health_reporter import generate_reports


@pytest.mark.unit
def test_generate_reports_creates_json_and_csv(tmp_path):
    alarms = [
        {
            "alarm_id": "LINK-DOWN",
            "severity": "Critical",
            "description": "Port down",
        }
    ]

    json_path, csv_path = generate_reports(
        alarms, hostname="test-bts", output_dir=str(tmp_path)
    )

    assert os.path.exists(json_path)
    assert os.path.exists(csv_path)

    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)
    assert data[0]["alarm_id"] == "LINK-DOWN"

    with open(csv_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert rows[0]["severity"] == "Critical"


@pytest.mark.unit
def test_generate_reports_empty_alarms(tmp_path):
    json_path, csv_path = generate_reports(
        [], hostname="test-bts", output_dir=str(tmp_path)
    )
    assert os.path.exists(json_path)
    assert os.path.exists(csv_path)