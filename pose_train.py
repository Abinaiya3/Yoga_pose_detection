from utils.pose_classifier import PoseClassifier

clf = PoseClassifier()

# Add training samples (angle values must be representative)
clf.add_example([160, 170, 175], 'Tadasana')
clf.add_example([120, 150, 145], 'Star Pose')
clf.add_example([110, 140, 135], 'Warrior Pose')

clf.train()
clf.save()

print("✅ Model trained and saved.")
