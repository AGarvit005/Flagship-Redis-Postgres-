from locust import HttpUser, task, between

class SDKUser(HttpUser):
    # Simulate a user polling every 1-3 seconds
    host = "http://127.0.0.1:8000"
    wait_time = between(1, 3) 

    @task
    def poll_config(self):
        # Replace with your actual Production API Key from the DB
        self.client.get("/sdk/config?sdk_key=_5THXW4_7hCL1yueYd6fqrcqrPfjNvrDYn6FKMmE_Yk")