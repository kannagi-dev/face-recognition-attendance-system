import cv2
import numpy as np
from PIL import Image
import os
print(cv2.__version__)

def run_face_recognition():
    dataset_path = "dataset"
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    face_samples = []
    ids = []
    label_map = {}  # maps folder name to numeric ID
    current_id = 0

    # loop through each folder
    for folder_name in os.listdir(dataset_path):
        folder_path = os.path.join(dataset_path, folder_name)
        if not os.path.isdir(folder_path):
            continue

        label_map[current_id] = folder_name  # e.g., 0: "alwar"
        image_files = os.listdir(folder_path)

        for image_file in image_files:
            image_path = os.path.join(folder_path, image_file)
            try:
                img = Image.open(image_path).convert('L')  # grayscale
                img_np = np.array(img, 'uint8')
                faces = detector.detectMultiScale(img_np)

                for (x, y, w, h) in faces:
                    face_samples.append(img_np[y:y+h, x:x+w])
                    ids.append(current_id)
            except Exception as e:
                print(f"Skipping {image_path}: {e}")

        current_id += 1

    recognizer.train(face_samples, np.array(ids))
    recognizer.write("trainer.yml")

    # save label map for later use
    with open("labels.txt", "w") as f:
        for id, name in label_map.items():
            f.write(f"{id}:{name}\n")

    print("✅ Training complete. trainer.yml and labels.txt created!")

if __name__ == "__main__":
    run_face_recognition()
