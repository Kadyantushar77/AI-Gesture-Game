
import cv2
import mediapipe as mp
import time
from pynput.keyboard import Controller, Key

# Keyboard control
keyboard = Controller()

# MediaPipe setup
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)

previous_x = None
movement_threshold = 0.08

last_action = 0
cooldown = 0.5

while True:

    success, frame = cap.read()

    if not success:
        print("Camera not found!")
        break

    frame = cv2.flip(frame, 1)

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    gesture = "NO HAND"

    if results.multi_hand_landmarks:

        hand_landmarks = results.multi_hand_landmarks[0]

        mp_draw.draw_landmarks(
            frame,
            hand_landmarks,
            mp_hands.HAND_CONNECTIONS
        )

        landmarks = hand_landmarks.landmark

        index_open = landmarks[8].y < landmarks[6].y
        middle_open = landmarks[12].y < landmarks[10].y
        ring_open = landmarks[16].y < landmarks[14].y
        little_open = landmarks[20].y < landmarks[18].y

        current_x = landmarks[0].x

        if previous_x is not None:

            movement = current_x - previous_x

            if movement < -movement_threshold:
                gesture = "LEFT"

            elif movement > movement_threshold:
                gesture = "RIGHT"

        previous_x = current_x

        if index_open and middle_open and ring_open and little_open:
            gesture = "JUMP"

        elif not index_open and not middle_open and not ring_open and little_open:
            gesture = "SLIDE"

        elif not index_open and not middle_open and not ring_open and not little_open:
            gesture = "NEUTRAL"

    else:
        previous_x = None

    # Send keyboard commands
    current_time = time.time()

    if current_time - last_action > cooldown:

        if gesture == "LEFT":
            keyboard.press(Key.left)
            keyboard.release(Key.left)
            last_action = current_time

        elif gesture == "RIGHT":
            keyboard.press(Key.right)
            keyboard.release(Key.right)
            last_action = current_time

        elif gesture == "JUMP":
            keyboard.press(Key.up)
            keyboard.release(Key.up)
            last_action = current_time

        elif gesture == "SLIDE":
            keyboard.press(Key.down)
            keyboard.release(Key.down)
            last_action = current_time

    cv2.putText(
        frame,
        "GESTURE: " + gesture,
        (20, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        3
    )

    cv2.imshow("AI Gesture Game Control", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
hands.close()
cv2.destroyAllWindows()
