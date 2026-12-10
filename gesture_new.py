import os
import time
import urllib.request

import cv2
import mediapipe as mp
import pyautogui

# ---------- Settings ----------
CAMERA_INDEX = 0          # change to 1 if the wrong camera opens
SCROLL_AMOUNT = 150       # how far each scroll step moves
COOLDOWNS = {             # seconds to wait between repeats of an action
    "scroll": 0.08,
    "slide": 1.0,
    "volume": 0.30,
}

MODEL_PATH = "hand_landmarker.task"
MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
)

GESTURES = {
    0: "Fist: Volume DOWN",
    1: "1 finger: Scroll UP",
    2: "2 fingers: Scroll DOWN",
    3: "3 fingers: NEXT slide",
    4: "4 fingers: PREVIOUS slide",
    5: "Open palm: Volume UP",
}

# Lines drawn between hand landmarks (the new API has no drawing helper)
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17),
]

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

last_action_time = {key: 0.0 for key in COOLDOWNS}


def ensure_model():
    """Download the hand model file once, next to this script."""
    if os.path.exists(MODEL_PATH):
        return True
    print("Downloading hand_landmarker.task (about 8 MB)...")
    try:
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
        print("Download complete.")
        return True
    except Exception as err:
        print("Could not download the model:", err)
        print("Download it manually from:\n", MODEL_URL)
        print("and save it as hand_landmarker.task in this folder.")
        return False


def count_fingers(lm):
    """Return how many fingers are up (0-5) from hand landmarks."""
    count = 0

    # Thumb: compare distance to the pinky base (works for either hand)
    thumb_tip, thumb_ip, pinky_mcp = lm[4], lm[3], lm[17]
    if abs(thumb_tip.x - pinky_mcp.x) > abs(thumb_ip.x - pinky_mcp.x):
        count += 1

    # Other four fingers: tip higher on screen than the middle joint
    for tip, pip in ((8, 6), (12, 10), (16, 14), (20, 18)):
        if lm[tip].y < lm[pip].y:
            count += 1
    return count


def ready(kind):
    now = time.time()
    if now - last_action_time[kind] >= COOLDOWNS[kind]:
        last_action_time[kind] = now
        return True
    return False


def perform(fingers):
    if fingers == 0 and ready("volume"):
        pyautogui.press("volumedown")
    elif fingers == 1 and ready("scroll"):
        pyautogui.scroll(SCROLL_AMOUNT)
    elif fingers == 2 and ready("scroll"):
        pyautogui.scroll(-SCROLL_AMOUNT)
    elif fingers == 3 and ready("slide"):
        pyautogui.press("right")
    elif fingers == 4 and ready("slide"):
        pyautogui.press("left")
    elif fingers == 5 and ready("volume"):
        pyautogui.press("volumeup")


def draw_hand(frame, lm):
    h, w = frame.shape[:2]
    points = [(int(p.x * w), int(p.y * h)) for p in lm]
    for a, b in HAND_CONNECTIONS:
        cv2.line(frame, points[a], points[b], (255, 212, 0), 2)
    for pt in points:
        cv2.circle(frame, pt, 4, (0, 255, 166), -1)


def main():
    if not ensure_model():
        return

    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("Could not open the camera. Check permissions or CAMERA_INDEX.")
        return

    options = HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=MODEL_PATH),
        running_mode=RunningMode.VIDEO,
        num_hands=1,
        min_hand_detection_confidence=0.7,
        min_tracking_confidence=0.6,
    )

    enabled = True
    start = time.perf_counter()
    last_ts = -1

    with HandLandmarker.create_from_options(options) as landmarker:
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            frame = cv2.flip(frame, 1)  # mirror view
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

            # Timestamps must always increase in VIDEO mode
            ts = int((time.perf_counter() - start) * 1000)
            if ts <= last_ts:
                ts = last_ts + 1
            last_ts = ts

            result = landmarker.detect_for_video(mp_image, ts)

            label = "No hand detected"
            if result.hand_landmarks:
                lm = result.hand_landmarks[0]
                draw_hand(frame, lm)

                fingers = count_fingers(lm)
                label = GESTURES.get(fingers, f"{fingers} fingers")
                if enabled:
                    perform(fingers)

            status = "CONTROL: ON" if enabled else "CONTROL: PAUSED"
            color = (0, 255, 166) if enabled else (0, 159, 255)
            cv2.putText(frame, status, (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
            cv2.putText(frame, label, (15, 75),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 212, 0), 2)
            cv2.putText(frame, "C = pause/resume   Q = quit",
                        (15, frame.shape[0] - 15),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)

            cv2.imshow("Hand Gesture Controller", frame)

            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                break
            if key == ord("c"):
                enabled = not enabled

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()