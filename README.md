# FaceVision

FaceVision is a local desktop application for real-time webcam face detection and
face recognition. It uses OpenCV and the YuNet ONNX model to find faces in a live
video stream, then compares them with locally stored face samples.

The project is intended to run privately on the user's computer. Registered face
images and names are stored in the `data/people` directory; no face data is sent
to an external service.

## Features

- Real-time webcam face detection
- Local face registration with a name
- Local similarity-based recognition
- Start menu built with Tkinter
- Registered-person management, including deletion
- YuNet face-detection model loaded from an ONNX file
- Adjustable camera target resolution of 1920 x 1080

## Requirements

- Windows
- Python 3.11 or newer
- A webcam
- A graphical desktop environment

The Python dependencies are listed in `requirements.txt`.

## Installation

From a PowerShell terminal in the project root:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell does not allow the virtual environment activation script, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## Running the application

Start FaceVision from the project root:

```powershell
python src\main.py
```

The start window appears first. Select **Open camera** to begin the webcam view.

## Using FaceVision

### Registering a person

1. Open the camera.
2. Point the webcam at a face.
3. Press `R` to select the largest detected face.
4. Type the person's name.
5. Press `Enter` to save the face sample.
6. Press `Esc` to cancel registration.

Each registration is saved as a PNG image under `data\people` and recorded in
`data\people\people.json`.

### Recognising faces

After one or more people are registered, their names appear in the camera view when
a detected face is sufficiently similar to a saved sample. Unrecognised faces are
labelled **Unknown**.

### Managing people

From the start window, select **Manage people** to:

- View registered names and sample counts
- Refresh the list
- Delete a person and all of their local samples

### Camera controls

| Key | Action |
| --- | --- |
| `R` | Register the largest detected face |
| `Enter` | Save a pending registration |
| `Esc` | Cancel registration or close the camera |
| `Q` | Close the camera |

## Project structure

```text
src/
  main.py                 Application entry point and camera loop
  camera/camera.py        Webcam capture
  detectors/yunet.py      YuNet face detection
  recognition/face_registry.py
                            Local face registration and matching
  ui/menu.py              Tkinter start menu and people manager
data/
  people/                 Registered people and face samples
models/
  face_detection_yunet_2023mar.onnx
docs/                     Project documentation
requirements.txt          Python dependencies
pyproject.toml            Project metadata and tool configuration
```

## Troubleshooting

### Webcam cannot be opened

- Ensure the webcam is connected and not being used by another application.
- Grant camera permission to Python or Windows Terminal.
- The application currently uses camera index `0`.

### No face is detected

- Improve lighting and point the camera directly at the subject.
- Move closer to the camera and keep the face inside the frame.
- Make sure `models\face_detection_yunet_2023mar.onnx` is present.

### Tkinter window does not appear

- Confirm that the virtual environment uses a complete Python installation.
- Run the application from a graphical desktop session rather than a headless
  terminal or remote shell.

### Import or module errors

Run the application from the project root and keep the virtual environment active:

```powershell
cd C:\path\to\V0.1-FaceVision
.venv\Scripts\Activate.ps1
python src\main.py
```