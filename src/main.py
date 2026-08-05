import cv2

from camera.camera import Camera
from detectors.yunet import YuNetDetector
from recognition.face_registry import FaceRegistry
from ui.menu import StartMenu

WINDOW_NAME = "FaceVision"
MODEL_PATH = "models/face_detection_yunet_2023mar.onnx"
PEOPLE_PATH = "data/people"
CAMERA_WIDTH = 1920
CAMERA_HEIGHT = 1080


def crop_face(frame, face):
    """Return the detected face region, clipped to the frame bounds."""
    x, y, width, height = face[:4].astype(int)
    frame_height, frame_width = frame.shape[:2]
    left, top = max(x, 0), max(y, 0)
    right, bottom = min(x + width, frame_width), min(y + height, frame_height)
    return frame[top:bottom, left:right]


def run_camera() -> None:
    """Run face detection until the user closes the camera window."""
    webcam = Camera(width=CAMERA_WIDTH, height=CAMERA_HEIGHT)
    detector = YuNetDetector(MODEL_PATH)
    registry = FaceRegistry(PEOPLE_PATH)
    pending_face = None
    registration_name = ""

    if not webcam.start():
        print("Error: Unable to open webcam.")
        return

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, CAMERA_WIDTH, CAMERA_HEIGHT)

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
                    face_image = crop_face(frame, face)
                    name = registry.identify(face_image) if face_image.size else None
                    label = name or "Unknown"

                    cv2.rectangle(
                        frame,
                        (x, y),
                        (x + width, y + height),
                        (0, 255, 0),
                        2,
                    )
                    cv2.putText(
                        frame,
                        f"{label}: {confidence:.2f}",
                        (x, max(y - 10, 20)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 0),
                        2,
                    )

            cv2.putText(
                frame,
                "R: register largest face | Q / Esc: exit",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2,
            )
            if pending_face is not None:
                cv2.putText(
                    frame,
                    f"Name: {registration_name}_  (Enter: save, Esc: cancel)",
                    (10, 60),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 255),
                    2,
                )

            cv2.imshow(WINDOW_NAME, frame)
            key = cv2.waitKey(1) & 0xFF

            if pending_face is not None:
                if key in (13, 10):
                    if registration_name.strip():
                        saved_path = registry.register(registration_name, pending_face)
                        print(f"Registered {registration_name!r} locally in {saved_path}.")
                        pending_face = None
                        registration_name = ""
                elif key == 27:
                    pending_face = None
                    registration_name = ""
                elif key == 8:
                    registration_name = registration_name[:-1]
                elif 32 <= key <= 126:
                    registration_name += chr(key)
                continue

            if key in (ord("q"), 27):
                break
            if key == ord("r"):
                if faces is None or len(faces) == 0:
                    print("No face detected to register.")
                    continue

                largest_face = max(faces, key=lambda face: face[2] * face[3])
                face_image = crop_face(frame, largest_face)
                if face_image.size == 0:
                    print("Could not extract the detected face.")
                    continue

                pending_face = face_image.copy()
                registration_name = ""

    finally:
        webcam.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    StartMenu(run_camera, PEOPLE_PATH).show()
