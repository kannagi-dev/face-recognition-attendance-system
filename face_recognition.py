import cv2

def run_recognize_face():
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read("trainer.yml") 
    names = ["kannagi","ambani"]
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Cannot open webcam")
        return "Unknown"
    recognized_name = "Unknown"
    print("Camera started. Press q to quit.")
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        for (x, y, w, h) in faces:
            face = gray[y:y+h, x:x+w]
            label, confidence = recognizer.predict(face)

            if confidence < 80 and label < len(names):
                recognized_name = names[label]
            else:
                recognized_name = "Unknown"

            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(
                frame,
                recognized_name,
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 0),
                2
            )

        cv2.imshow("Face Recognition", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        # stop if face recognized OR q pressed
        if recognized_name != "Unknown":
            cv2.waitKey(200)
            break
        

    cap.release()
    
    cv2.destroyAllWindows()
    return recognized_name


# -------- RUN DIRECTLY --------
if __name__ == "__main__":
    name = run_recognize_face()
    print("Recognized:", name)
 