import cv2


class YuNetDetector:
    """Handles face detection using the YuNet model."""

    def __init__(self, model_path: str):
        self.detector = cv2.FaceDetectorYN.create(
            model=model_path,
            config="",
            input_size=(320, 320),
            score_threshold=0.7,
            nms_threshold=0.3,
            top_k=5000,
        )

    def detect(self, frame):
        """Detect faces in a frame."""

        height, width = frame.shape[:2]

        self.detector.setInputSize((width, height))

        _, faces = self.detector.detect(frame)

        return faces