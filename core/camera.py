import cv2


class Camera:

    def __init__(self, camera_id=0):
        self.cap = cv2.VideoCapture(camera_id)

    def is_opened(self):
        return self.cap.isOpened()

    def read(self):
        return self.cap.read()

    def release(self):
        self.cap.release()