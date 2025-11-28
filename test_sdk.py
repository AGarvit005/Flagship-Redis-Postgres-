import pytest
from simple_sdk import FlagShipClient

# Mock the network so we don't need the server running
class MockClient(FlagShipClient):
    def __init__(self):
        # Skip network init
        self.ruleset = {}
        self.sdk_key = "test"
        self.server_url = "http://fake"

    def set_config(self, config):
        self.ruleset = config
    
    def _send_event(self, flag_key, variant, context):
        pass # Do nothing

def test_hashing_consistency():
    """Test that the same user ALWAYS gets the same bucket"""
    client = MockClient()
    
    # User "alice" + Flag "new-checkout" always hashes to bucket 42
    bucket1 = client._get_bucket_value("new-checkout", "alice")
    bucket2 = client._get_bucket_value("new-checkout", "alice")
    
    assert bucket1 == bucket2
    assert bucket1 == 41 # MurmurHash3 specific result

def test_targeting_rules():
    """Test that specific rules override the hash"""
    client = MockClient()
    
    # Define a rule: VIPs get TRUE
    config = {
        "new-checkout": {
            "is_on": True,
            "rules": [
                {"attribute": "email", "operator": "CONTAINS", "value": "@vip.com", "variant": True}
            ]
        }
    }
    client.set_config(config)

    # 1. VIP User -> Should match Rule (True)
    assert client.get_variation("new-checkout", {"email": "ceo@vip.com"}) is True

    # 2. Random User -> Should match NO rules -> Fallback to Hash
    # (We don't care about the specific hash here, just that it didn't crash)
    result = client.get_variation("new-checkout", {"email": "random@gmail.com", "id": "123"})
    assert result in [True, False]

def test_global_kill_switch():
    """Test that is_on=False disables everything"""
    client = MockClient()
    config = {
        "new-checkout": {
            "is_on": False, # <--- GLOBAL OFF
            "rules": [
                {"attribute": "email", "operator": "CONTAINS", "value": "@vip.com", "variant": True}
            ]
        }
    }
    client.set_config(config)

    # Even a VIP should get False because the flag is globally OFF
    assert client.get_variation("new-checkout", {"email": "ceo@vip.com"}) is False