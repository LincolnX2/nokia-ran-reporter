import logging
import xml.etree.ElementTree as ET
from ncclient import manager


def connect_to_device(host, username, password, port=830):
    """Connect to a NETCONF device."""
    return manager.connect(
        host=host,
        port=port,
        username=username,
        password=password,
        hostkey_verify=False,
        device_params={"name": "default"},
        timeout=30,
    )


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


def setup_logging():
    logger = logging.getLogger("RAN_Reporter")
    logger.setLevel(logging.DEBUG)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        )
        logger.addHandler(handler)
    return logger