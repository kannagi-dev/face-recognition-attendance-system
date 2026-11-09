
import cv2
import sqlite3
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def run_recognize_face():

    trainer_path = BASE_DIR / "trainer.yml"
    labels_path = BASE_DIR / "labels.txt"

    # Check required model files
    if not trainer_path.exists():
        raise RuntimeError("trainer.yml is missing. Train the face model first.")

    if not labels_path.exists():
        raise RuntimeError("labels.txt is missing.")

    # Load trained model
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(str(trainer_path))

    # Load registered student names
    names = {}

    with open(labels_path, "r", encoding="utf-8") as file:
        for line in file:
            if ":" in line:
                student_id, student_name = line.strip().split(":", 1)
                names[int(student_id)] = student_name.strip()

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )

    if face_cascade.empty():
        raise RuntimeError("Face detection classifier could not load.")

    # Open webcam
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not cap.isOpened():
        cap.release()
        raise RuntimeError(
            "Camera could not be opened. Close other apps using your webcam."
        )

    window_name = "Smart Presence - Face Recognition"

    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(window_name, 600, 600)

    recognized_name = None
    recognition_start = None
    result = None

    print("Camera started. Press Q to cancel.")

    try:
        while True:

            ret, frame = cap.read()

            if not ret:
                raise RuntimeError("Could not read from webcam.")

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            faces = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.3,
                minNeighbors=5
            )

            current_name = None

            for (x, y, w, h) in faces:

                face = gray[y:y+h, x:x+w]

                label, confidence = recognizer.predict(face)

                if confidence < 80 and label in names:
                    current_name = names[label]

                color = (0, 255, 0) if current_name else (0, 0, 255)

                cv2.rectangle(
                    frame, (x, y), (x+w, y+h), color, 2
                )

                cv2.putText(
                    frame,
                    current_name or "Unknown",
                    (x, max(y-10, 25)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    color,
                    2
                )

            if current_name:

                if current_name == recognized_name:
                    pass
                else:
                    recognized_name = current_name
                    recognition_start = cv2.getTickCount()

                elapsed = (
                    cv2.getTickCount() - recognition_start
                ) / cv2.getTickFrequency()

                cv2.putText(
                    frame,
                    "Recognizing...",
                    (15, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2
                )

                if elapsed >= 2:
                    result = recognized_name
                    break

            else:
                recognized_name = None
                recognition_start = None

            cv2.imshow(window_name, frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()

    return result


def mark_attendance(recognized_name):

    db_path = BASE_DIR / "attendance.db"
    conn = sqlite3.connect(str(db_path))

    try:
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id FROM students WHERE LOWER(name) = LOWER(?)",
            (recognized_name,)
        )

        student = cursor.fetchone()

        if student is None:
            return "Student not found in database."

        student_id = student[0]

        now = datetime.now()
        attendance_date = now.strftime("%Y-%m-%d")
        attendance_time = now.strftime("%H:%M:%S")

        # Check whether attendance already exists today
        cursor.execute(
            """
            SELECT id FROM attendance
            WHERE student_id = ? AND date = ?
            """,
            (student_id, attendance_date)
        )

        existing = cursor.fetchone()

        if existing:
            return "ALREADY PRESENT"

        cursor.execute(
            """
            INSERT INTO attendance (student_id, date, time)
            VALUES (?, ?, ?)
            """,
            (student_id, attendance_date, attendance_time)
        )

        conn.commit()

        return "PRESENT"

    except sqlite3.Error as error:
        conn.rollback()
        raise RuntimeError("Attendance database error: " + str(error))

    finally:
        conn.close()
