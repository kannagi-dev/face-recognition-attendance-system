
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
    count = 0

    print("Starting camera. Press q to quit.")

    while True:
        ret, frame = cap.read()

        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            face = gray[y:y+h, x:x+w]

            count += 1
            cv2.imwrite(
                os.path.join(save_path, f"{count}.jpg"),
                face
            )

            cv2.rectangle(
                frame, (x, y), (x+w, y+h), (255, 0, 0), 2
            )

            cv2.putText(
                frame, str(count), (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                (0, 255, 0), 2
            )

        cv2.imshow("Capturing Faces", frame)

        if cv2.waitKey(1) & 0xFF == ord('q') or count >= 50:
            break

    cap.release()
    cv2.destroyAllWindows()

    print(f"Captured {count} images for {person_name}")

    return count
