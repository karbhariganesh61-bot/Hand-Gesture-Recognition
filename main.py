import cv2

# Open Webcam
cap = cv2.VideoCapture(0)

print("Starting Hand Gesture Recognition...")

while True:

    # Capture Video Frame
    success, frame = cap.read()

    if not success:
        print("Unable to access webcam")
        break

    # Flip Camera
    frame = cv2.flip(frame, 1)

    # Display Application Title
    cv2.putText(
        frame,
        "Hand Gesture Recognition",
        (30, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    # Display Webcam
    cv2.imshow("Hand Gesture Recognition", frame)

    # Press Q to Exit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release Webcam
cap.release()

cv2.destroyAllWindows()