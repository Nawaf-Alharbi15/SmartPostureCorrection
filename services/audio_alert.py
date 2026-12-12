import time
import winsound

from config import (
    ALERT_DELAY,
    ALERT_COOLDOWN,
    AUDIO_PATH
)


class AudioAlert:

    def __init__(self):
        self.bad_since = None
        self.last_alert = None

    def update(self, status):

        now = time.monotonic()

        if status != "Bad":

            if self.bad_since is not None:
                self.stop()

            self.bad_since = None
            self.last_alert = None
            return

        if self.bad_since is None:
            self.bad_since = now

        bad_duration = now - self.bad_since

        if bad_duration < ALERT_DELAY:
            return

        if (
            self.last_alert is None
            or now - self.last_alert >= ALERT_COOLDOWN
        ):
            self.play()
            self.last_alert = now

    def play(self):
        winsound.PlaySound(
            AUDIO_PATH,
            winsound.SND_FILENAME |
            winsound.SND_ASYNC
        )

    def stop(self):
        winsound.PlaySound(None, 0)