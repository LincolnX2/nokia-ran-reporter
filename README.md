# Nokia RAN Health Reporter

A Python-based NETCONF automation project designed for **Nokia RAN Back Office / Network Automation** workflows. It connects to a NETCONF-capable network element, retrieves and parses RAN alarms from YANG/XML payloads, and is structured with software-engineering discipline for safe testing before live-network deployment.

## Engineering Focus

- **NETCONF / YANG Automation**: Uses `ncclient` to establish SSH/NETCONF sessions and interact with `ietf-alarms` YANG models.
- **Pure-Function XML Parsing**: Namespace-agnostic alarm extraction that converts raw NETCONF XML into structured Python dictionaries.
- **Error Handling & Resilience**: Graceful handling of authentication failures, transport/timeout errors, malformed XML, and unreachable devices.
- **Structured Logging**: Audit-friendly console and file logging for operational visibility.
- **Automated Testing (Level 1 Lab)**:
  - **Unit tests** for XML parsing and report generation.
  - **Integration tests** against a local mock NETCONF SSH server using `pytest-netconf` (valid auth and failed auth paths).
- **Safe-by-Design**: Starts with strictly **read-only** operations before introducing write/configuration-change workflows.

## Project Structure

```text
nokia-ran-reporter/
├── src/
│   ├── __init__.py
│   └── health_reporter.py      # NETCONF connection, alarm retrieval, XML parser, logging
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # Shared pytest fixtures (sample alarm XML)
│   ├── test_connection.py      # Mock NETCONF server auth tests (pytest-netconf)
│   └── test_xml_parsing.py     # Unit tests for YANG/XML alarm parser
├── pytest.ini                  # Test markers, pythonpath, logging config
├── requirements.txt            # Python dependencies
└── .gitignore