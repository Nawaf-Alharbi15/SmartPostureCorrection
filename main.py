import cv2
import time

from core.camera import Camera
from core.pose_detector import PoseDetector
from core.posture_analyzer import PostureAnalyzer
from services.audio_alert import AudioAlert


def main():

    camera = Camera()
    detector = None
    alert = AudioAlert()

    try:

        if not camera.is_opened():
            print("Failed to open camera")
            return

        detector = PoseDetector()
        analyzer = PostureAnalyzer()

        start_time = time.monotonic()
        last_timestamp = -1

        while True:

            success, frame = camera.read()

            if not success:
                break

            frame = cv2.rotate(
                frame,
                cv2.ROTATE_90_CLOCKWISE
            )

            timestamp_ms = int(
                (time.monotonic() - start_time) * 1000
            )

            timestamp_ms = max(
                timestamp_ms,
                last_timestamp + 1
            )

            last_timestamp = timestamp_ms

            result = detector.detect(
                frame,
                timestamp_ms
            )

            posture = analyzer.analyze(result, frame)

            frame = detector.draw_landmarks(
                frame,
                result
            )

            if posture is not None:

                status = posture["status"]
                torso = posture["torso_angle"]
                neck = posture["neck_angle"]
                direction = posture["direction"]

                alert.update(status)

                if status == "Good":
                    color = (0, 255, 0)
                else:
                    color = (0, 0, 255)

                cv2.putText(
                    frame,
                    f"{status} Posture",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    color,
                    2
                )

                cv2.putText(
                    frame,
                    f"Torso: {torso:.1f}",
                    (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    color,
                    2
                )

                cv2.putText(
                    frame,
                    f"Neck: {neck:.1f}",
                    (20, 120),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 255),
                    2
                )

                cv2.putText(
                    frame,
                    f"Facing: {direction}",
                    (20, 160),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )

            else:

                alert.update("Unknown")

                cv2.putText(
                    frame,
                    "Adjust camera / No pose",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 255),
                    2
                )

            cv2.imshow(
                "Smart Posture Correction",
                frame
            )

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break

            if key == ord("r"):
                analyzer.facing_direction = None
                alert.update("Unknown")

    finally:

        alert.stop()
        camera.release()

        if detector is not None:
            detector.close()

        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()