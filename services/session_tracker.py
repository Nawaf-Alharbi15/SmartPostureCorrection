
import time


class SessionTracker:

    def __init__(self):
        self.running = False
        self.start_time = None
        self.last_update = None
        self.current_status = "Unknown"

        self.good_time = 0
        self.bad_time = 0
        self.unknown_time = 0

    def start(self):
        self.running = True
        self.start_time = time.monotonic()
        self.last_update = self.start_time
        self.current_status = "Unknown"

        self.good_time = 0
        self.bad_time = 0
        self.unknown_time = 0

    def update(self, status):
        if not self.running:
            return

        now = time.monotonic()
        elapsed = now - self.last_update

        if self.current_status == "Good":
            self.good_time += elapsed

        elif self.current_status == "Bad":
            self.bad_time += elapsed

        else:
            self.unknown_time += elapsed

        self.current_status = status
        self.last_update = now

    def stop(self):
        if not self.running:
            return None

        self.update(self.current_status)
        self.running = False

        total_time = (
            self.good_time
            + self.bad_time
            + self.unknown_time
        )

        detected_time = self.good_time + self.bad_time

        good_percentage = 0
        bad_percentage = 0

        if detected_time > 0:
            good_percentage = (
                self.good_time / detected_time
            ) * 100

            bad_percentage = (
                self.bad_time / detected_time
            ) * 100

        return {
            "total_time": total_time,
            "good_time": self.good_time,
            "bad_time": self.bad_time,
            "unknown_time": self.unknown_time,
            "good_percentage": good_percentage,
            "bad_percentage": bad_percentage
        }
