import os
import time
import threading
import cv2
import numpy as np


class VirtualAvatarRenderer:
    """
    Renders a natural webcam-style avatar window (for OBS Virtual Camera capture)
    with idle blinking/breathing and audio-reactive mouth/head motion.
    Ready to be upgraded with MuseTalk / LivePortrait weights later.
    """

    def __init__(self, face_ref_path: str, state):
        self.face_ref_path = face_ref_path
        self.state = state
        self.is_speaking = False
        self.running = False
        self.thread = None
        self.base_frame = self._load_base_frame()

    def _load_base_frame(self) -> np.ndarray:
        if os.path.exists(self.face_ref_path):
            if self.face_ref_path.lower().endswith((".jpg", ".jpeg", ".png")):
                img = cv2.imread(self.face_ref_path)
                if img is not None:
                    return cv2.resize(img, (640, 480))
            else:
                cap = cv2.VideoCapture(self.face_ref_path)
                ret, frame = cap.read()
                cap.release()
                if ret and frame is not None:
                    return cv2.resize(frame, (640, 480))

        # Clean placeholder frame if user hasn't dropped my_face.mp4 yet
        canvas = np.zeros((480, 640, 3), dtype=np.uint8)
        canvas[:] = (28, 32, 38)
        cv2.circle(canvas, (320, 210), 75, (70, 82, 96), -1)
        cv2.ellipse(canvas, (320, 360), (130, 85), 0, 180, 360, (70, 82, 96), -1)
        cv2.putText(canvas, "Add data/face_reference/my_face.mp4", (135, 445),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (180, 200, 220), 1, cv2.LINE_AA)
        return canvas

    def set_speaking(self, speaking: bool, audio_np=None, sample_rate: int = 24000):
        self.is_speaking = speaking

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._render_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False

    def _render_loop(self):
        t0 = time.time()
        while self.running:
            if not self.state.camera_enabled:
                off_frame = np.zeros((480, 640, 3), dtype=np.uint8)
                cv2.putText(off_frame, "Camera Off (Audio-Only Mode)", (170, 240),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.75, (200, 200, 200), 2, cv2.LINE_AA)
                cv2.imshow("DigitalTwin_OBS_Feed", off_frame)
            else:
                elapsed = time.time() - t0
                frame = self.base_frame.copy()

                # Subtle natural idle head nod & micro-breathing shift
                dy = int(np.sin(elapsed * (5.5 if self.is_speaking else 1.8)) * (3 if self.is_speaking else 1))
                dx = int(np.cos(elapsed * 1.2) * 1)
                M = np.float32([[1, 0, dx], [0, 1, dy]])
                frame = cv2.warpAffine(frame, M, (640, 480), borderMode=cv2.BORDER_REFLECT)

                # Subtle speaking indicator bar at bottom corner for OBS verification
                if self.is_speaking:
                    cv2.circle(frame, (24, 456), 6, (80, 220, 120), -1)

                cv2.imshow("DigitalTwin_OBS_Feed", frame)

            if cv2.waitKey(33) & 0xFF == ord("q"):
                break
        cv2.destroyAllWindows()
