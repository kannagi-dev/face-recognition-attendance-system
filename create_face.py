import cv2
import os

# Load Haar cascade for face detection
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# Name of the person
person_name = "ambani"  # change this to your user
save_path = f"dataset/{person_name}"
os.makedirs(save_path, exist_ok=True)

cap = cv2.VideoCapture(0)  # change 0 → 1 if needed
count = 0

print("Starting camera. Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        count += 1
        face = gray[y:y+h, x:x+w]

        # Save face image
        cv2.imwrite(f"{save_path}/{count}.jpg", face)

        # Draw rectangle + count
        cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
        cv2.putText(frame, str(count), (x, y-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

    cv2.imshow("Capturing Faces", frame)

    # Stop after 50 faces or if 'q' pressed
    if cv2.waitKey(1) & 0xFF == ord('q') or count >= 50:
        break

cap.release()
cv2.destroyAllWindows()
print(f"Captured {count} face images for {person_name}.")
