import csv
import json
import logging
import os
import socket
import time
import xml.etree.ElementTree as ET
from datetime import datetime
from ncclient import manager
from ncclient.transport.errors import AuthenticationError, TransportError


def setup_logging(log_dir="logs"):
    """Configure logging to both console and timestamped log file."""
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(
        log_dir, f"ran_health_{datetime.now().strftime('%Y-%m-%d')}.log"
    )

    logger = logging.getLogger("RAN_Reporter")
    logger.setLevel(logging.DEBUG)

    if not logger.handlers:
        formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s"
        )
        c_handler = logging.StreamHandler()
        c_handler.setFormatter(formatter)

        f_handler = logging.FileHandler(log_file, encoding="utf-8")
        f_handler.setFormatter(formatter)

        logger.addHandler(c_handler)
        logger.addHandler(f_handler)

    return logger


def connect_to_device(host, username, password, port=830, retries=3, timeout=30):
    """Connect via NETCONF with retry logic for transient failures."""
    last_exc = None
    for attempt in range(1, retries + 1):
        try:
            return manager.connect(
                host=host,
                port=port,
                username=username,
                password=password,
                hostkey_verify=False,
                device_params={"name": "default"},
                timeout=timeout,
            )
        except AuthenticationError:
            # Do not retry invalid credentials
            raise
        except (socket.timeout, TransportError) as exc:
            last_exc = exc
            if attempt < retries:
                time.sleep(2 * attempt)
            else:
                raise last_exc


def get_active_alarms(conn):
    """Send NETCONF <get> request for ietf-alarms and return raw XML."""
    alarm_filter = """
    <alarms xmlns="urn:ietf:params:xml:ns:yang:ietf-alarms">
      <alarm-list/>
    </alarms>
    """
    response = conn.get(filter=("subtree", alarm_filter))
    return response.data_xml


def parse_alarms_xml(xml_data):
    """Pure function: parse NETCONF XML alarm response into a list of dicts."""
    root = ET.fromstring(xml_data)
    alarms = []
    for alarm in root.findall(".//*{*}alarm"):
        alarms.append(
            {
                "alarm_id": alarm.findtext("{*}alarm-type-id") or "Unknown",
                "severity": alarm.findtext("{*}severity") or "Unknown",
                "description": alarm.findtext("{*}description") or "No Description",
            }
        )
    return alarms


def generate_reports(alarms, hostname, output_dir="reports"):
    """Save alarms to JSON and CSV files with timestamped names."""
    os.makedirs(output_dir, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    base_name = f"{hostname}_alarms_{stamp}"

    json_path = os.path.join(output_dir, f"{base_name}.json")
    csv_path = os.path.join(output_dir, f"{base_name}.csv")

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(alarms, f, indent=4)

    if alarms:
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=alarms[0].keys())
            writer.writeheader()
            writer.writerows(alarms)
    else:
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f, fieldnames=["alarm_id", "severity", "description"]
            )
            writer.writeheader()

    return json_path, csv_path


def run_health_report(host, username, password, port=830):
    """Main orchestrator for read-only alarm report."""
    logger = setup_logging()
    logger.info(f"=== Starting Nokia RAN Health Reporter for {host} ===")

    conn = None
    try:
        conn = connect_to_device(host, username, password, port=port)
        logger.info(f"Connected to {host}:{port}")

        raw_xml = get_active_alarms(conn)
        alarms = parse_alarms_xml(raw_xml)
        logger.info(f"Retrieved {len(alarms)} active alarms")

        json_path, csv_path = generate_reports(alarms, host)
        logger.info(f"Reports saved: {json_path}, {csv_path}")
        return alarms

    except Exception as exc:
        logger.critical(f"Health report failed: {exc}")
        raise
    finally:
        if conn and conn.connected:
            conn.close_session()
            logger.info("NETCONF session closed.")