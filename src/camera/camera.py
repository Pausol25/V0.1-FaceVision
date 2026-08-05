import cv2


class Camera:
    """Handles webcam initialization and frame capture."""

    def __init__(self, camera_index: int = 0, width: int = 1920, height: int = 1080):
        self.camera_index = camera_index
        self.width = width
        self.height = height
        self.capture = None

    def start(self) -> bool:
        """Open the webcam."""
        self.capture = cv2.VideoCapture(self.camera_index)
        self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)

        return self.capture.isOpened()
    def read(self):
        """Read a frame from the webcam."""
        if self.capture is None:
            return None

        success, frame = self.capture.read()
        if not success:
            return None

        return frame

    def release(self) -> None:
        """Release the webcam."""
        if self.capture is not None:
            self.capture.release()
            self.capture = None
