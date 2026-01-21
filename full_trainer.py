# yoga_ai_assistant/full_trainer.py

import os, cv2, csv
import numpy as np
import pandas as pd
import mediapipe as mp
from sklearn.neighbors import KNeighborsClassifier
import joblib

INPUT_IMAGE_DIR = "data"
OUTPUT_CSV_DIR = "data/raw_landmarks"
MODEL_PATH = "models/pose_knn.pkl"

os.makedirs(OUTPUT_CSV_DIR, exist_ok=True)
os.makedirs("models", exist_ok=True)

mp_pose = mp.solutions.pose
pose = mp_pose.Pose(static_image_mode=True)

print("🔍 Extracting landmarks from images...")

for folder in os.listdir(INPUT_IMAGE_DIR):
    folder_path = os.path.join(INPUT_IMAGE_DIR, folder)
    if not os.path.isdir(folder_path) or folder == "raw_landmarks":
        continue

    output_csv = os.path.join(OUTPUT_CSV_DIR, f"{folder}.csv")
    with open(output_csv, mode='w', newline='') as f:
        writer = csv.writer(f)
        for img_file in os.listdir(folder_path):
            if not img_file.lower().endswith(('.jpg', '.jpeg', '.png')):
                continue
            img = cv2.imread(os.path.join(folder_path, img_file))
            results = pose.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
            if results.pose_landmarks:
                row = []
                for lm in results.pose_landmarks.landmark:
                    row.extend([lm.x, lm.y, lm.z, lm.visibility])
                writer.writerow(row)

print("✅ Landmark extraction complete.")

# Train KNN
X, y = [], []
for csv_file in os.listdir(OUTPUT_CSV_DIR):
    label = csv_file.split(".")[0]
    data = pd.read_csv(os.path.join(OUTPUT_CSV_DIR, csv_file), header=None)
    for _, row in data.iterrows():
        X.append(row.values)
        y.append(label)

model = KNeighborsClassifier(n_neighbors=3)
model.fit(X, y)
joblib.dump((model, list(set(y))), MODEL_PATH)
print(f"✅ Model trained and saved at {MODEL_PATH}")
