
import cv2
import os

def capture_faces(person_name):

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )

    save_path = os.path.join("dataset", person_name)
    os.makedirs(save_path, exist_ok=True)

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Camera could not be opened!")
        return 0

    count = 0
    target_images = 30
    frame_count = 0

    print("Starting camera. Look at the camera.")
    print("Press Q to quit.")

    while count < target_images:

        ret, frame = cap.read()

        if not ret:
            break

        frame_count += 1

        # Resize frame for faster face detection
        small_frame = cv2.resize(
            frame, (640, 480)
        )

        gray = cv2.cvtColor(
            small_frame, cv2.COLOR_BGR2GRAY
        )

        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.2,
            minNeighbors=5,
            minSize=(80, 80)
        )

        for (x, y, w, h) in faces:

            # Capture only every 3rd frame
            if frame_count % 3 == 0 and count < target_images:

                face = gray[y:y+h, x:x+w]

                face = cv2.resize(face, (200, 200))

                count += 1

                cv2.imwrite(
                    os.path.join(save_path, f"{count}.jpg"),
                    face
                )

            cv2.rectangle(
                small_frame,
                (x, y),
                (x+w, y+h),
                (255, 0, 0),
                2
            )

        cv2.putText(
            small_frame,
            f"Captured: {count}/{target_images}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.imshow("Capturing Faces", small_frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

    print(f"Captured {count} images for {person_name}")

    return count
