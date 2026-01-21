from sklearn.neighbors import KNeighborsClassifier
import numpy as np
import os
import pickle

class PoseClassifier:
    def __init__(self):
        self.model = KNeighborsClassifier(n_neighbors=1)
        self.X = []
        self.y = []

    def add_example(self, angles, label):
        # angles is expected to be a list of 3 values: [shoulder_angle, knee_angle, hip_angle]
        self.X.append(angles)
        self.y.append(label)

    def train(self):
        self.model.fit(self.X, self.y)

    def predict(self, angles):
        # angles should also be a list of 3 values
        return self.model.predict([angles])[0]

    def save(self, path='utils/pose_model.pkl'):
        with open(path, 'wb') as f:
            pickle.dump((self.model, self.X, self.y), f)

    def load(self, path='utils/pose_model.pkl'):
        if os.path.exists(path):
            with open(path, 'rb') as f:
                self.model, self.X, self.y = pickle.load(f)
        else:
            print("⚠️ No model found. Train and save first.")
