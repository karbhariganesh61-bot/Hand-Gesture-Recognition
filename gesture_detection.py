import cv2
import mediapipe as mp
import pyautogui
import os
import time
from datetime import datetime

# MediaPipe setup
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)

# Screenshot folder
os.makedirs("screenshots", exist_ok=True)

# Action cooldown
last_gesture = None
last_action_time = 0
COOLDOWN = 1.0


# Count four fingers
def count_fingers(hand_landmarks):

    landmarks = hand_landmarks.landmark

    fingers = []

    fingers.append(landmarks[8].y < landmarks[6].y)
    fingers.append(landmarks[12].y < landmarks[10].y)
    fingers.append(landmarks[16].y < landmarks[14].y)
    fingers.append(landmarks[20].y < landmarks[18].y)

    return sum(fingers)


# Detect thumb direction
def detect_thumb(landmarks):

    thumb_tip = landmarks[4]
    thumb_base = landmarks[2]

    if thumb_tip.y < thumb_base.y - 0.05:
        return "THUMB UP"

    elif thumb_tip.y > thumb_base.y + 0.05:
        return "THUMB DOWN"

    return "FIST"


# Main program
while True:

    success, frame = cap.read()

    if not success:
        break

    frame = cv2.flip(frame, 1)

    rgb_frame = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )

    results = hands.process(rgb_frame)

    gesture = "NO HAND"
    action = "NO ACTION"

    if results.multi_hand_landmarks:

        hand_landmarks = results.multi_hand_landmarks[0]

        mp_draw.draw_landmarks(
            frame,
            hand_landmarks,
            mp_hands.HAND_CONNECTIONS
        )

        landmarks = hand_landmarks.landmark

        finger_count = count_fingers(hand_landmarks)

        # Gesture recognition

        if finger_count == 0:

            gesture = detect_thumb(landmarks)

        elif finger_count == 1:
            gesture = "ONE"

        elif finger_count == 2:
            gesture = "TWO"

        elif finger_count == 3:
            gesture = "THREE"

        elif finger_count == 4:
            gesture = "OPEN HAND"

        # Gesture actions

        if gesture == "ONE":
            action = "NEXT VIDEO"

        elif gesture == "TWO":
            action = "VOLUME UP"

        elif gesture == "THREE":
            action = "PREVIOUS VIDEO"

        elif gesture == "FIST":
            action = "PAUSE / PLAY"

        elif gesture == "OPEN HAND":
            action = "SCREENSHOT"

        elif gesture == "THUMB UP":
            action = "VOLUME UP"

        elif gesture == "THUMB DOWN":
            action = "VOLUME DOWN"

        # Execute action once when gesture changes

        current_time = time.time()

        if (
            gesture != last_gesture
            and current_time - last_action_time > COOLDOWN
        ):

            if gesture == "ONE":
                pyautogui.press("right")

            elif gesture == "TWO":
                pyautogui.press("volumeup")

            elif gesture == "THREE":
                pyautogui.press("left")

            elif gesture == "FIST":
                pyautogui.press("space")

            elif gesture == "OPEN HAND":

                filename = datetime.now().strftime(
                    "screenshot_%Y%m%d_%H%M%S.png"
                )

                pyautogui.screenshot().save(
                    os.path.join("screenshots", filename)
                )

            elif gesture == "THUMB UP":
                pyautogui.press("volumeup")

            elif gesture == "THUMB DOWN":
                pyautogui.press("volumedown")

            if gesture in [
                "ONE", "TWO", "THREE", "FIST",
                "OPEN HAND", "THUMB UP", "THUMB DOWN"
            ]:
                last_action_time = current_time

        last_gesture = gesture

    else:
        last_gesture = None

    # Display gesture
    cv2.putText(
        frame,
        "Gesture: " + gesture,
        (20, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    # Display action
    cv2.putText(
        frame,
        "Action: " + action,
        (20, 100),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 0, 0),
        2
    )

    cv2.imshow(
        "AI Smart Hand Gesture Controller",
        frame
    )

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break


cap.release()
hands.close()
cv2.destroyAllWindows()