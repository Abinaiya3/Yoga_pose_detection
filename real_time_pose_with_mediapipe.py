import cv2
import mediapipe as mp
import numpy as np
import pyttsx3
import time
import os
import csv
from datetime import datetime
from utils.angles import calculate_angle
from utils.pose_classifier import PoseClassifier

# --- Init ---
mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose
classifier = PoseClassifier()
classifier.load()

engine = pyttsx3.init()
def speak(msg):
    print(f"🔊 {msg}")
    engine.say(msg)
    engine.runAndWait()

# Pose sequence and instructions
pose_sequence = ["tadasana", "star_pose", "warrior_pose"]
pose_instructions = {
    "tadasana": [
        "Stand straight with your feet together.",

"Relax your shoulders — keep a shoulder angle of about 160 degrees.",

"Raise your arms slowly while keeping elbows extended — aim for an elbow angle of 170 degrees.",

"Tighten your legs slightly — your knee angle should be around 175 degrees.",

"Inhale deeply and stretch your spine upward.",

"Hold the position and breathe steadily."
    ],
    "star_pose": [
        "Stand with your feet wide apart and arms stretched sideways.",

"Keep your arms at shoulder level, forming a shoulder angle of about 120 degrees.",

"Slightly bend your elbows — maintain an elbow angle of 150 degrees.",

"Keep a soft bend in your knees — aim for a knee angle of 145 degrees.",

"Engage your core and gaze forward.",

"Breathe deeply and hold this symmetrical stance."


    ],
    "warrior_pose": [
        "Step one foot forward and bend your front knee into a strong stance.",

"Lift your arms straight in front or sideways — your shoulder angle should be around 110 degrees.",

"Keep elbows slightly relaxed — hold an elbow angle of about 140 degrees.",

"Your front leg should be bent at a knee angle close to 135 degrees.",

"Ensure your back leg is strong and straight for stability.",

"Lift your chest and breathe deeply as you hold the position."
    ]
}

# --- Logging Setup ---
os.makedirs("data", exist_ok=True)
log_file_path = "data/session_logs.csv"
if not os.path.exists(log_file_path):
    with open(log_file_path, mode="w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["username", "pose", "timestamp"])

def log_pose(username, pose):
    with open(log_file_path, mode="a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([username, pose, datetime.now().strftime("%Y-%m-%d %H:%M:%S")])

# Replace with actual username from Flask
username = "test_user"

def extract_landmark_features(landmarks):
    features = []
    for lm in landmarks.landmark:
        features.extend([lm.x, lm.y, lm.z, lm.visibility])
    return features

# Start webcam
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if not cap.isOpened():
    print("❌ Could not open webcam.")
    exit()
else:
    print("✅ Webcam opened successfully.")

with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
    current_index = 0
    correct_count = 0
    total_required = 30  # Frames needed to confirm correct pose
    last_instruction_time = 0  # Cooldown for repeating instructions

    while cap.isOpened() and current_index < len(pose_sequence):
        target_pose = pose_sequence[current_index]

        # 📣 Announce current pose clearly
        speak(f"Now we are going to do {target_pose.replace('_', ' ').title()}")
        time.sleep(1)
        for instruction in pose_instructions[target_pose]:
            speak(instruction)
            time.sleep(1)

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False
            results = pose.process(image)
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

            try:
                landmarks = results.pose_landmarks
                if landmarks:
                    mp_drawing.draw_landmarks(image, landmarks, mp_pose.POSE_CONNECTIONS)
                    features = extract_landmark_features(landmarks)
                    predicted_pose = classifier.predict(features)

                    cv2.putText(image, f"Pose: {predicted_pose}", (10, 40),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

                    if predicted_pose == target_pose:
                        correct_count += 1
                        if correct_count >= total_required:
                            speak(f"✅ Good job! {target_pose.replace('_', ' ').title()} is correct.")
                            log_pose(username, target_pose)
                            correct_count = 0
                            current_index += 1
                            break  # Move to the next pose
                    else:
                        correct_count = 0
                        if time.time() - last_instruction_time > 5:
                            speak("Incorrect pose. Please adjust.")
                            for instruction in pose_instructions[target_pose]:
                                speak(instruction)
                                time.sleep(1)
                            last_instruction_time = time.time()

            except Exception as e:
                print("Error:", e)

            cv2.imshow('Yoga Pose Assistant', image)
            if cv2.waitKey(10) & 0xFF == ord('q'):
                cap.release()
                cv2.destroyAllWindows()
                exit()

    speak("🎉 All poses completed! Great session!")
    cap.release()
    cv2.destroyAllWindows()
