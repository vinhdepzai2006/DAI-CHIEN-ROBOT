"""Đọc webcam bằng OpenCV. Tự thử nhiều camera / backend để tăng khả năng mở được."""
import os


class Camera:
    def __init__(self, index=0, width=640, height=480):
        import cv2
        self._cv2 = cv2
        indices = [index] + [i for i in (0, 1, 2) if i != index]
        if os.name == "nt":
            backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY]
        else:
            backends = [cv2.CAP_ANY]
        self.cap = None
        self.info = ""
        for idx in indices:
            for be in backends:
                cap = cv2.VideoCapture(idx, be)
                if cap.isOpened():
                    ok, _ = cap.read()
                    if ok:
                        self.cap, self.info = cap, f"camera {idx}"
                        break
                cap.release()
            if self.cap is not None:
                break
        if self.cap is None:
            raise RuntimeError("Không mở được camera nào. Hãy đóng các app đang dùng camera "
                               "(Zoom, Teams, Camera của Windows, pose_demo...) rồi thử lại")
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

    def read(self):
        ok, frame = self.cap.read()
        return frame if ok else None

    def release(self):
        if self.cap is not None:
            self.cap.release()
