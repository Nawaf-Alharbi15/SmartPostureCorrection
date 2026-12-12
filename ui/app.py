
import customtkinter as ctk
import cv2
import time

from PIL import Image
from core.camera import Camera
from core.pose_detector import PoseDetector
from core.posture_analyzer import PostureAnalyzer
from services.audio_alert import AudioAlert
from services.session_tracker import SessionTracker


class PostureApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Smart Posture Correction")
        self.geometry("1000x850")

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.running = False
        self.camera = None
        self.detector = None
        self.analyzer = None
        self.after_id = None

        self.alert = AudioAlert()
        self.tracker = SessionTracker()

        self.create_ui()

        self.protocol("WM_DELETE_WINDOW", self.close_app)

    def create_ui(self):

        self.title_label = ctk.CTkLabel(
            self,
            text="Smart Posture Correction",
            font=("Arial", 28, "bold")
        )
        self.title_label.pack(pady=15)

        self.camera_label = ctk.CTkLabel(
            self,
            text="Camera Inactive",
            width=640,
            height=400,
            fg_color="#181818",
            corner_radius=12
        )
        self.camera_label.pack(pady=10)

        self.status_label = ctk.CTkLabel(
            self,
            text="Ready to Start",
            font=("Arial", 22, "bold"),
            text_color="gray"
        )
        self.status_label.pack(pady=5)

        self.angle_label = ctk.CTkLabel(
            self,
            text="Torso: -- | Neck: -- | Facing: --"
        )
        self.angle_label.pack(pady=5)

        self.button_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.button_frame.pack(pady=10)

        self.start_button = ctk.CTkButton(
            self.button_frame,
            text="Start Session",
            fg_color="#16a34a",
            hover_color="#15803d",
            command=self.start_session,
            width=180,
            height=40
        )
        self.start_button.pack(side="left", padx=10)

        self.stop_button = ctk.CTkButton(
            self.button_frame,
            text="Stop Session",
            fg_color="#dc2626",
            hover_color="#b91c1c",
            command=self.stop_session,
            state="disabled",
            width=180,
            height=40
        )
        self.stop_button.pack(side="left", padx=10)

        self.summary_label = ctk.CTkLabel(
            self,
            text="Session statistics will appear here.",
            font=("Arial", 17),
            justify="left"
        )
        self.summary_label.pack(pady=10)

    def start_session(self):

        if self.running:
            return

        try:
            self.camera = Camera()

            if not self.camera.is_opened():
                raise RuntimeError("Could not open camera")

            self.detector = PoseDetector()
            self.analyzer = PostureAnalyzer()

        except Exception as error:
            self.release_resources()
            self.status_label.configure(
                text=str(error),
                text_color="#ef4444"
            )
            return

        self.start_time = time.monotonic()
        self.last_timestamp = -1

        self.tracker.start()
        self.running = True

        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")

        self.summary_label.configure(
            text="Session in progress..."
        )

        self.update_frame()

    def update_frame(self):

        self.after_id = None

        if not self.running:
            return

        success, frame = self.camera.read()

        if not success:
            self.tracker.update("Unknown")
            self.stop_session()
            self.status_label.configure(
                text="Camera disconnected",
                text_color="#ef4444"
            )
            return

        frame = cv2.rotate(
            frame,
            cv2.ROTATE_90_CLOCKWISE
        )

        timestamp = int(
            (time.monotonic() - self.start_time) * 1000
        )

        timestamp = max(
            timestamp,
            self.last_timestamp + 1
        )

        self.last_timestamp = timestamp

        result = self.detector.detect(frame, timestamp)

        posture = self.analyzer.analyze(result, frame)

        frame = self.detector.draw_landmarks(frame, result)

        if posture is not None:

            status = posture["status"]

            self.tracker.update(status)
            self.alert.update(status)

            color = (
                "#22c55e" if status == "Good"
                else "#ef4444"
            )

            self.status_label.configure(
                text=f"{status} Posture",
                text_color=color
            )

            self.angle_label.configure(
                text=(
                    f"Torso: {posture['torso_angle']:.1f}°"
                    f" | Neck: {posture['neck_angle']:.1f}°"
                    f" | Facing: {posture['direction']}"
                )
            )

        else:

            self.tracker.update("Unknown")
            self.alert.update("Unknown")

            self.status_label.configure(
                text="No Pose Detected",
                text_color="#eab308"
            )

            self.angle_label.configure(
                text="Torso: -- | Neck: -- | Facing: --"
            )

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        image = Image.fromarray(rgb_frame)
        image.thumbnail((640, 400))

        self.camera_image = ctk.CTkImage(
            light_image=image,
            dark_image=image,
            size=image.size
        )

        self.camera_label.configure(
            image=self.camera_image,
            text=""
        )

        self.after_id = self.after(15, self.update_frame)

    def stop_session(self):

        if not self.running:
            return

        self.running = False

        summary = self.tracker.stop()

        if self.after_id is not None:
            self.after_cancel(self.after_id)
            self.after_id = None

        self.release_resources()

        self.camera_label.configure(
            image=None,
            text="Camera Inactive"
        )

        self.status_label.configure(
            text="Session Completed",
            text_color="#22c55e"
        )

        self.angle_label.configure(
            text="Torso: -- | Neck: -- | Facing: --"
        )

        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")

        self.show_summary(summary)

    def format_time(self, seconds):

        seconds = int(seconds)

        minutes, seconds = divmod(seconds, 60)
        hours, minutes = divmod(minutes, 60)

        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    def show_summary(self, summary):

        if summary is None:
            return

        total = self.format_time(summary["total_time"])
        good = self.format_time(summary["good_time"])
        bad = self.format_time(summary["bad_time"])
        unknown = self.format_time(summary["unknown_time"])

        good_percentage = summary["good_percentage"]
        bad_percentage = summary["bad_percentage"]

        self.summary_label.configure(
            text=(
                f"SESSION SUMMARY\n\n"
                f"Total Duration: {total}\n"
                f"Good Posture: {good} ({good_percentage:.1f}%)\n"
                f"Bad Posture: {bad} ({bad_percentage:.1f}%)\n"
                f"Not Detected: {unknown}"
            )
        )

    def release_resources(self):

        self.alert.update("Unknown")
        self.alert.stop()

        if self.camera is not None:
            self.camera.release()
            self.camera = None

        if self.detector is not None:
            self.detector.close()
            self.detector = None

    def close_app(self):

        if self.running:
            self.stop_session()

        self.destroy()
