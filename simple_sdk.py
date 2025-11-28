import mmh3
import requests
import time

class FlagShipClient:
    def __init__(self, sdk_key, server_url="http://127.0.0.1:8000"):
        self.sdk_key = sdk_key
        self.server_url = server_url
        self.ruleset = {} # The in-memory cache
        
        # In a real SDK, this would run in a background thread
        self.refresh_rules() 

    def refresh_rules(self):
        """Fetch the latest config from the Data Plane"""
        try:
            print("Fetching latest rules from server...")
            response = requests.get(
                f"{self.server_url}/sdk/config", 
                params={"sdk_key": self.sdk_key}
            )
            if response.status_code == 200:
                self.ruleset = response.json()
                print(f"Rules updated! Loaded {len(self.ruleset)} flags.")
            else:
                print(f"Error fetching rules: {response.status_code}")
        except Exception as e:
            print(f"Network error: {e}")

    def _get_bucket_value(self, key, context_id):
        """
        DETERMINISTIC HASHING (The Magic)
        Hashes (FlagKey + UserID) -> 0-100
        """
        # Combine flag key and user ID to ensure unique buckets per flag
        hash_input = f"{key}:{context_id}"
        
        # MurmurHash3 returns a 32-bit integer
        hash_val = mmh3.hash(hash_input)
        
        # Modulo 100 to get a percentage (0-99), then add 1
        # Use abs() because hash can be negative
        bucket = (abs(hash_val) % 100) + 1
        return bucket


    def _check_rule(self, rule, context):
        """Helper to check if a single rule matches the user context"""
        attr = rule.get('attribute')
        operator = rule.get('operator')
        value = rule.get('value')
        
        # Get the user's attribute (e.g., context['email'])
        user_value = context.get(attr)
        
        if not user_value:
            return False # User doesn't have this attribute

        # OPERATOR LOGIC
        if operator == "EQUALS":
            return user_value == value
        elif operator == "CONTAINS":
            return value in user_value
        elif operator == "IN":
            return user_value in value
        
        return False

    def get_variation(self, flag_key, context, default=False):
            """
            Evaluates the flag, handles rules/hashing, logs the event, 
            and returns the final decision.
            """
            # Start with the default value
            result = default
            
            flag_config = self.ruleset.get(flag_key)
            
            # 1. Check if flag exists
            if not flag_config:
                result = default
                
            # 2. Check if flag is globally OFF
            elif not flag_config['is_on']:
                result = default
                
            else:
                # 3. Check Targeting Rules
                matched_rule = False
                rules = flag_config.get('rules') or []
                
                for rule in rules:
                    if self._check_rule(rule, context):
                        result = rule['variant']
                        matched_rule = True
                        break # Stop at the first matching rule
                
                # 4. Fallback to Hashing (if no rule matched)
                if not matched_rule:
                    user_id = context.get('id')
                    if user_id:
                        bucket = self._get_bucket_value(flag_key, user_id)
                        # For this MVP, we assume a 50/50 split for the hashing layer
                        # In a real app, this 50 would come from the JSON config
                        result = True if bucket <= 50 else False
                    else:
                        # No ID provided? Cannot hash. Return default.
                        result = default

            # --- ANALYTICS ---
            # Log the exposure event before returning to the app
            self._send_event(flag_key, result, context)
            
            return result

    def _send_event(self, flag_key, variant, context):
            """Fire and forget event logging"""
            try:
                payload = {
                    "type": "exposure",
                    "flag_key": flag_key,
                    "variant": str(variant),
                    "user_id": context.get("id", "anonymous")
                }
                # Send asynchronously (simulated here with a short timeout)
                requests.post(f"{self.server_url}/events", json=payload, timeout=0.5)
            except:
                pass # Never crash the app for analytics