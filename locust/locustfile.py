import random
from locust import HttpUser, task, between


class DeviceStatsUser(HttpUser):
    wait_time = between(0.5, 2)
    user_id = None
    device_id = None

    def on_start(self):
        suffix = random.randint(1, 999999)
        # create user
        r = self.client.post(
            "/api/v1/users/",
            json={"username": f"user_{suffix}", "email": f"user_{suffix}@test.com"},
        )
        if r.status_code == 200:
            self.user_id = r.json()["id"]
            self.device_id = f"dev-{suffix}"
            # add device
            self.client.post(
                f"/api/v1/users/{self.user_id}/devices",
                json={"device_id": self.device_id, "name": f"Sensor {suffix}", "user_id": self.user_id},
            )

    @task(5)
    def post_stat(self):
        if not self.device_id:
            return
        self.client.post(
            f"/api/v1/stats/{self.device_id}",
            json={
                "x": random.uniform(-100, 100),
                "y": random.uniform(-100, 100),
                "z": random.uniform(-100, 100),
            },
        )

    @task(2)
    def list_stats(self):
        if not self.device_id:
            return
        self.client.get(f"/api/v1/stats/{self.device_id}")

    @task(1)
    def trigger_device_analysis(self):
        if not self.device_id:
            return
        self.client.post(f"/api/v1/stats/{self.device_id}/analyze")

    @task(1)
    def trigger_user_analysis(self):
        if not self.user_id:
            return
        self.client.post(f"/api/v1/users/{self.user_id}/analyze")

    @task(1)
    def health_check(self):
        self.client.get("/health")
