# Hand Gesture Controller

Control your computer with your hand. This Python app uses your webcam, OpenCV and MediaPipe to detect one hand in real time and counts the raised fingers to trigger actions: scroll a page, switch presentation slides and change the volume.

A fun student project for learning computer vision, working with hardware (the webcam) and automating your computer.

## Gestures

| Gesture | Action |
|---|---|
| Fist | Volume down |
| 1 finger | Scroll up |
| 2 fingers | Scroll down |
| 3 fingers | Next slide |
| 4 fingers | Previous slide |
| Open palm | Volume up |

**Keyboard controls (in the camera window):** `C` pauses or resumes control, `Q` or `Esc` quits.

## Requirements

- Windows 10/11 (macOS and Linux may work, but volume keys can differ)
- A webcam
- Python 3.10 or newer (3.11 or 3.12 recommended)

## Installation

1. Clone the repository and open the folder:
   ```
   git clone https://github.com/YOUR-USERNAME/hand-gesture-controller.git
   cd hand-gesture-controller
   ```
2. Create and activate a virtual environment:
   ```
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
   If PowerShell blocks the script, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first.
3. Install the packages:
   ```
   python -m pip install --upgrade pip
   python -m pip install mediapipe opencv-python pyautogui
   ```

## Usage

```
python gesture_new.py
```

The first run downloads a small hand model file (`hand_landmarker.task`, about 8 MB), so an internet connection is needed once. After that it works offline.

Tips for best results:
- Use good, even lighting.
- Show one hand clearly, with your palm facing the camera.
- Open a PowerPoint slideshow or a long web page to try the scrolling and slide gestures.

## Project structure

```
hand-gesture-controller/
├── gesture_new.py        # main app (current MediaPipe Tasks API)
├── hand_landmarker.task  # model, downloaded automatically
├── requirements.txt
└── README.md
```

## Customizing

Open `gesture_new.py` and change the settings at the top:

- `CAMERA_INDEX`: use `1` if the wrong camera opens
- `SCROLL_AMOUNT`: how far each scroll step moves
- `COOLDOWNS`: how fast actions repeat
- `GESTURES` and the `perform()` function: remap fingers to any action

## Troubleshooting

| Problem | Fix |
|---|---|
| `module 'mediapipe' has no attribute 'solutions'` | Newer MediaPipe removed that API. Use `gesture_new.py`, which supports it. |
| `No matching distribution found for mediapipe` | Your Python version is too new or too old for the package. Use Python 3.12. |
| `WinError 4551` (Application Control policy) | Windows Smart App Control or an admin policy is blocking a DLL. Check **Windows Security > App & browser control**, or use a personal computer. |
| Black or wrong camera window | Allow camera access in Windows settings, or change `CAMERA_INDEX`. |
| Mouse jumps to a corner and the app stops | This is PyAutoGUI's built-in fail-safe. Run the app again. |

## Safety note

The app sends real key presses and scroll events to your computer while control is on. Press `C` to pause it whenever you don't want gestures to trigger actions.

## Built with

- [Python](https://www.python.org/)
- [OpenCV](https://opencv.org/)
- [MediaPipe](https://ai.google.dev/edge/mediapipe)
- [PyAutoGUI](https://pyautogui.readthedocs.io/)

## License

MIT License. Free to use and modify for learning.
