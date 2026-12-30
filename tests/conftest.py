import pytest


@pytest.fixture
def sample_alarm_xml():
    return """
    <data>
      <alarms xmlns="urn:ietf:params:xml:ns:yang:ietf-alarms">
        <alarm-list>
          <alarm>
            <alarm-type-id>LINK-DOWN</alarm-type-id>
            <severity>Critical</severity>
            <description>Port down</description>
          </alarm>
        </alarm-list>
      </alarms>
    </data>
    """