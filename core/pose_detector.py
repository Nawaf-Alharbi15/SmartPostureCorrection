import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision


class PoseDetector:

    def __init__(self):
        options = vision.PoseLandmarkerOptions(
            base_options=python.BaseOptions(
                model_asset_path="models/pose_landmarker_lite.task"
            ),
            running_mode=vision.RunningMode.VIDEO,
            num_poses=1
        )

        self.detector = vision.PoseLandmarker.create_from_options(options)

    def detect(self, frame, timestamp_ms):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        return self.detector.detect_for_video(image, timestamp_ms)

    def draw_landmarks(self, frame, result):
        height, width = frame.shape[:2]

        for pose in result.pose_landmarks:
            for landmark in pose:
                if landmark.visibility < 0.5:
                    continue

                x = int(landmark.x * width)
                y = int(landmark.y * height)

                cv2.circle(frame, (x, y), 4, (0, 255, 0), -1)

        return frame

    def close(self):
        self.detector.close()