import pytest
from ncclient.transport.errors import AuthenticationError
from pytest_netconf import NetconfServer
from health_reporter import connect_to_device


@pytest.mark.integration
def test_successful_connection(netconf_server: NetconfServer):
    # Configure mock server credentials and dynamic port
    netconf_server.username = "admin"
    netconf_server.password = "admin"
    port = netconf_server.port

    # Register expected RPC request and mock response if the test queries the device
    expected_request = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<nc:rpc xmlns:nc="urn:ietf:params:xml:ns:netconf:base:1.0" message-id="{message_id}">'
        "<nc:get><nc:filter type='subtree'/></nc:get>"
        "</nc:rpc>"
    )
    mock_response = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<rpc-reply message-id="{message_id}" xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">'
        "<data/>"
        "</rpc-reply>"
    )
    netconf_server.expect_request(expected_request).respond_with(mock_response)

    # Connect and verify session status
    conn = connect_to_device("localhost", "admin", "admin", port=port)
    assert conn.connected is True
    conn.close_session()


@pytest.mark.integration
def test_failed_auth_connection(netconf_server: NetconfServer):
    netconf_server.username = "admin"
    netconf_server.password = "correct_password"
    port = netconf_server.port

    with pytest.raises(AuthenticationError):
        connect_to_device("localhost", "admin", "wrong_password", port=port)