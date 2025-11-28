# run_demo.py
from simple_sdk import FlagShipClient

# PASTE YOUR API KEY HERE
SDK_KEY = "_5THXW4_7hCL1yueYd6fqrcqrPfjNvrDYn6FKMmE_Yk"
client = FlagShipClient(SDK_KEY)

users = [
    # Should Match Rule 1 (Contains @vip.com)
    {"id": "user1", "email": "ceo@vip.com", "plan": "free"}, 
    
    # Should Match Rule 2 (Plan == premium)
    {"id": "user2", "email": "dave@gmail.com", "plan": "premium"},
    
    # Should Match NO Rules -> Fallback to Hashing (50/50)
    {"id": "user3", "email": "regular@gmail.com", "plan": "basic"},
]

print("\n--- Testing Targeting Engine ---")
for user in users:
    result = client.get_variation("new-payment-flow", user)
    print(f"User {user['email']}: {'✅ ON' if result else '❌ OFF'}")