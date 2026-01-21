import numpy as np
from sklearn.neighbors import KNeighborsClassifier
import joblib
import os

class PoseClassifier:
    def __init__(self):
        self.model = None
        self.labels = []
    
    def train(self, X, y):
        self.model = KNeighborsClassifier(n_neighbors=3)
        self.model.fit(X, y)
        self.labels = list(set(y))

    def predict(self, landmarks):
        if self.model:
            return self.model.predict([landmarks])[0]
        return "Unknown"

    def save(self, path='models/pose_knn.pkl'):
        joblib.dump((self.model, self.labels), path)

    def load(self, path='models/pose_knn.pkl'):
        if os.path.exists(path):
            self.model, self.labels = joblib.load(path)
