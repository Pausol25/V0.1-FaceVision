import cv2

from camera.camera import Camera
from detectors.yunet import YuNetDetector


WINDOW_NAME = "FaceVision"
MODEL_PATH = "models/face_detection_yunet_2023mar.onnx"


def main():
    webcam = Camera()
    detector = YuNetDetector(MODEL_PATH)

    if not webcam.start():
        print("Error: Unable to open webcam.")
        return

    try:
        while True:
            frame = webcam.read()

            if frame is None:
                break

            faces = detector.detect(frame)
            if faces is not None:
                for face in faces:
                    x, y, width, height = face[:4].astype(int)
                    confidence = float(face[-1])

                    cv2.rectangle(
                        frame,
                        (x, y),
                        (x + width, y + height),
                        (0, 255, 0),
                        2,
                    )
                    cv2.putText(
                        frame,
                        f"Face: {confidence:.2f}",
                        (x, max(y - 10, 20)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 0),
                        2,
                    )

            cv2.imshow(WINDOW_NAME, frame)
            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                break

    finally:
        webcam.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
