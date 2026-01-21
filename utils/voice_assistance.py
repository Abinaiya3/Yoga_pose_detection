# Voice Feedback
if pose_label != last_pose:
    instructions = pose_instructions.get(pose_label, ["Pose unknown."])
    speak(f"You are doing {pose_label}")
    for step in instructions:
        speak(step)
    speak("Inhale... Exhale...")
    last_pose = pose_label
    feedback_given = False
    log_file.write(f"{pose_label}\n")
