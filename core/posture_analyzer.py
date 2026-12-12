import math
from config import (
    MIN_TORSO_ANGLE,
    MAX_TORSO_ANGLE,
    MIN_VISIBILITY
)


class PostureAnalyzer:

    def __init__(self):
        self.facing_direction = None

    def calculate_angle(self, upper, lower):
        dx = upper[0] - lower[0]
        dy = lower[1] - upper[1]

        return math.degrees(math.atan2(dx, dy))

    def detect_direction(self, nose, ear):

     difference = nose.x - ear.x

     print(f"Nose: {nose.x:.3f}, Ear: {ear.x:.3f}, Diff: {difference:.3f}")

     if abs(difference) < 0.015:
        return None

     if difference > 0:
        return 1

     return -1

    def analyze(self, result, frame):

        if not result.pose_landmarks:
            return None

        landmarks = result.pose_landmarks[0]
        height, width = frame.shape[:2]

        left = [7, 11, 23]
        right = [8, 12, 24]

        side = max(
            [left, right],
            key=lambda ids: min(
                landmarks[i].visibility for i in ids
            )
        )

        if any(
            landmarks[i].visibility < MIN_VISIBILITY
            for i in side
        ):
            return None

        nose = landmarks[0]
        ear = landmarks[side[0]]

        if nose.visibility >= MIN_VISIBILITY:

          direction = self.detect_direction(nose, ear)

        if direction is not None:
          self.facing_direction = direction

        if self.facing_direction is None:
            return None

        ear, shoulder, hip = [
            (
                landmarks[i].x * width,
                landmarks[i].y * height
            )
            for i in side
        ]

        torso_angle = self.calculate_angle(
            shoulder, hip
        )

        neck_angle = self.calculate_angle(
            ear, shoulder
        )

        torso_angle *= self.facing_direction
        neck_angle *= self.facing_direction

        if MIN_TORSO_ANGLE <= torso_angle <= MAX_TORSO_ANGLE:
            status = "Good"
        else:
            status = "Bad"

        return {
            "neck_angle": neck_angle,
            "torso_angle": torso_angle,
            "status": status,
            "direction": (
                "Right" if self.facing_direction == 1
                else "Left"
            )
        }