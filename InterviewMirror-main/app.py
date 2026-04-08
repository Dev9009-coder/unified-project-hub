import os
import cv2
import time
import json
import base64
import numpy as np
import mediapipe as mp
from datetime import datetime
from flask import Flask, render_template, Response, jsonify, request, send_from_directory
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

app = Flask(__name__)

# =========================
# CONFIG & CONSTANTS
# =========================
QUESTIONS = {
    "Machine Learning": [
        "Introduce yourself in 30 seconds.",
        "Explain overfitting and how to handle it.",
        "Difference between supervised and unsupervised learning?",
        "Explain precision, recall, and F1-score.",
        "What is gradient descent?"
    ],
    "Web Development": [
        "Introduce yourself in 30 seconds.",
        "Difference between GET and POST?",
        "Explain REST API in simple terms.",
        "What is CORS and why does it happen?",
        "Explain authentication using JWT or sessions."
    ],
    "AWS/Cloud": [
        "Introduce yourself in 30 seconds.",
        "What is EC2 and why is it used?",
        "Difference between S3 and EBS?",
        "Explain IAM roles and policies.",
        "What is auto scaling and load balancing?"
    ]
}

HISTORY_FILE = "history.json"
REPORTS_FOLDER = "reports"
os.makedirs(REPORTS_FOLDER, exist_ok=True)

# =========================
# CORE AI ENGINE (Simplified for Web)
# =========================
mp_face = mp.solutions.face_mesh
face_mesh = mp_face.FaceMesh(
    refine_landmarks=True,
    max_num_faces=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

class InterviewState:
    def __init__(self):
        self.reset()

    def reset(self):
        self.total_frames = 0
        self.eye_contact_frames = 0
        self.stable_head_frames = 0
        self.last_nose = None
        self.start_time = time.time()
        self.current_q_index = 0
        self.domain = "Machine Learning"
        self.is_active = False

state = InterviewState()

def get_scores():
    eye_score = int((state.eye_contact_frames / max(1, state.total_frames)) * 100)
    head_score = int((state.stable_head_frames / max(1, state.total_frames)) * 100)
    # Mocking voice for now as browser audio capture needs JS
    voice_score = 75 
    silence_score = 80
    confidence = int((0.6 * eye_score) + (0.4 * head_score))
    
    return {
        "eye_contact": eye_score,
        "head_stability": head_score,
        "voice_energy": voice_score,
        "silence": silence_score,
        "confidence": confidence
    }

# =========================
# VIDEO STREAMING
# =========================
def gen_frames():
    camera = cv2.VideoCapture(0)
    while True:
        success, frame = camera.read()
        if not success:
            break
        else:
            frame = cv2.flip(frame, 1)
            if state.is_active:
                state.total_frames += 1
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = face_mesh.process(rgb)

                if results.multi_face_landmarks:
                    face_landmarks = results.multi_face_landmarks[0]
                    left_eye = face_landmarks.landmark[33]
                    right_eye = face_landmarks.landmark[263]
                    nose = face_landmarks.landmark[1]

                    # Eye contact logic
                    eye_mid_x = (left_eye.x + right_eye.x) / 2
                    if abs(nose.x - eye_mid_x) < 0.04:
                        state.eye_contact_frames += 1

                    # Stability logic
                    if state.last_nose:
                        dx = abs(nose.x - state.last_nose[0])
                        dy = abs(nose.y - state.last_nose[1])
                        if (dx + dy) < 0.012:
                            state.stable_head_frames += 1
                    state.last_nose = (nose.x, nose.y)

                    # Draw landmarks for visual feedback
                    for lm in [left_eye, right_eye, nose]:
                        cx, cy = int(lm.x * frame.shape[1]), int(lm.y * frame.shape[0])
                        cv2.circle(frame, (cx, cy), 3, (0, 255, 255), -1)

            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

# =========================
# ROUTES
# =========================
@app.route('/')
def index():
    return render_template('index.html', domains=list(QUESTIONS.keys()))

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/start_interview', methods=['POST'])
def start_interview():
    data = request.json
    state.reset()
    state.domain = data.get('domain', 'Machine Learning')
    state.is_active = True
    return jsonify({"status": "started", "questions": QUESTIONS[state.domain]})

@app.route('/get_status')
def get_status():
    if not state.is_active:
        return jsonify({"active": False})
    
    return jsonify({
        "active": True,
        "scores": get_scores(),
        "elapsed": int(time.time() - state.start_time)
    })

@app.route('/stop_interview', methods=['POST'])
def stop_interview():
    state.is_active = False
    scores = get_scores()
    
    session = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "domain": state.domain,
        "eye_contact": scores["eye_contact"],
        "head_stability": scores["head_stability"],
        "voice_energy_score": scores["voice_energy"],
        "silence_score": scores["silence"],
        "confidence": scores["confidence"]
    }
    
    # Save to history
    history = []
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f:
            history = json.load(f)
    history.append(session)
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history, f, indent=4)
        
    return jsonify({"status": "completed", "report": session})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5003, debug=True)
