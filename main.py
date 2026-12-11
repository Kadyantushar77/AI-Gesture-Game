import cv2
import mediapipe as mp
from pynput.keyboard import Controller, Key

keyboard = Controller()
current_key = None

# MediaPipe setup
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# Webcam
cap = cv2.VideoCapture(0)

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

        for hand_landmarks in results.multi_hand_landmarks:

            # Draw hand
            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            landmarks = hand_landmarks.landmark

            # Finger detection
            index_open = landmarks[8].y < landmarks[6].y
            middle_open = landmarks[12].y < landmarks[10].y
            ring_open = landmarks[16].y < landmarks[14].y
            little_open = landmarks[20].y < landmarks[18].y

            # Count open fingers
            fingers = sum([
                index_open,
                middle_open,
                ring_open,
                little_open
            ])

            # Gesture detection
            if fingers == 4:
                gesture = "JUMP"

            elif fingers == 1 and index_open:
                gesture = "LEFT"

            elif fingers == 2 and index_open and middle_open:
                gesture = "RIGHT"

            elif fingers == 1 and little_open:
                gesture = "SLIDE"

            elif fingers == 0:
                gesture = "NEUTRAL"

            else:
                gesture = "NEUTRAL"




        # Keyboard control
    new_key = None

    if gesture == "LEFT":
        new_key = Key.left

    elif gesture == "RIGHT":
        new_key = Key.right

    elif gesture == "JUMP":
        new_key = Key.up

    elif gesture == "SLIDE":
        new_key = Key.down

    # Change key only when gesture changes
    if new_key != current_key:

        # Release previous key
        if current_key is not None:
            keyboard.release(current_key)

        # Press new key
        if new_key is not None:
            keyboard.press(new_key)

        current_key = new_key
    # Display gesture
    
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

    # Press Q to quit
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()