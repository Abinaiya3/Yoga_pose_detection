from flask import Flask, render_template, request, redirect, url_for, session
import subprocess

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# Route: Home/Login page
@app.route('/')
def home():
    return render_template('login.html')

# Route: Login handler
@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']

    if username == 'testuser' and password == 'testpass':
        session['username'] = username
        return redirect(url_for('user_details'))
    else:
        return render_template('login.html', error="Invalid login. Please try again.")

# Route: User Details Page
@app.route('/user_details')
def user_details():
    if 'username' not in session:
        return redirect(url_for('home'))
    return render_template('user_details.html')

# Route: Start Yoga (form submission)
@app.route('/start_yoga', methods=['POST'])
def start_yoga():
    if 'username' not in session:
        return redirect(url_for('home'))

    user_data = {
        'name': request.form['name'],
        'age': request.form['age'],
        'gender': request.form['gender'],
        'height': request.form['height'],
        'weight': request.form['weight'],
        'fitness': request.form['fitness']
    }

    session['user_data'] = user_data
    return redirect(url_for('dashboard'))

# Route: Dashboard
@app.route('/dashboard')
def dashboard():
    if 'username' not in session or 'user_data' not in session:
        return redirect(url_for('home'))

    user_data = session['user_data']
    return render_template('dashboard.html', name=user_data['name'])

# ✅ Route: Start Session (launch yoga pose detection script)
@app.route('/start_session', methods=['GET','POST'])
def start_session():
    if 'username' not in session:
        return redirect(url_for('home'))

    try:
        subprocess.Popen(['python', 'real_time_pose_with_mediapipe.py'])
        return redirect(url_for('dashboard'))
    except Exception as e:
        return f"Failed to start session: {e}"

@app.route('/profile')
def profile():
    if 'username' not in session or 'user_data' not in session:
        return redirect(url_for('home'))
    
    user_data = session['user_data']
    return render_template('profile.html', user=user_data)
@app.route('/overview')
def overview():
    if 'user_data' not in session:
        return redirect(url_for('home'))

    fitness_level = session['user_data']['fitness']
    
    # Sample pose recommendations
    poses = {
        'Beginner': ['Tadasana', 'Child\'s Pose', 'Cat-Cow'],
        'Intermediate': ['Warrior I', 'Triangle Pose', 'Camel Pose'],
        'Advanced': ['Crow Pose', 'Headstand', 'Wheel Pose']
    }
    
    recommended_poses = poses.get(fitness_level, [])

    return render_template('overview.html', fitness_level=fitness_level, recommended_poses=recommended_poses)
import os

@app.route('/progress')
def progress():
    if 'username' not in session:
        return redirect(url_for('home'))

    progress_data = []
    if os.path.exists("progress_log.json"):
        with open("progress_log.json", "r") as f:
            for line in f:
                entry = json.loads(line)
                if entry['username'] == session['username']:
                    progress_data.append(entry)
    else:
        # File doesn't exist yet, maybe show a friendly message later
        print("Progress log not found. No data to show yet.")

    progress_data.reverse()
    return render_template('progress.html', progress_data=progress_data)



if __name__ == '__main__':
    app.run(debug=True)
