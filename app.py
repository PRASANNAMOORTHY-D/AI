from flask import Flask, render_template, request, redirect, url_for, jsonify
import cv2
import imutils
import time
from facial_detections import detectFace
from blink_detection import isBlinking
from mouth_tracking import mouthTrack
from object_detection import detectObject
from eye_tracker import gazeDetection
from head_pose_estimation import head_pose_detection 
import winsound
from datetime import datetime
import os
from flask_sqlalchemy import SQLAlchemy

# 1. Initialize Flask
app = Flask(__name__)

# 2. Database Configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:prasanna123@localhost/quizo'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- Database Model ---
class User(db.Model):
    __tablename__ = 'sign_up'
    email = db.Column(db.String(45), primary_key=True)
    username = db.Column(db.String(10), unique=True, nullable=False)
    password = db.Column(db.String(15), nullable=False)

# --- AI Proctoring Variables ---
global data_record
data_record = []
frequency = 2500
duration = 1000
cam = cv2.VideoCapture(0)

if (cam.isOpened() == False):
    cam.open()

# --- ROUTES FOR LOGIN & REGISTER ---

@app.route('/')
def home():
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        username = request.form.get('username')
        password = request.form.get('password')
        
        try:
            # Check if fields are empty
            if not email or not username or not password:
                return "Error: All fields are required!"
                
            new_user = User(email=email, username=username, password=password)
            db.session.add(new_user)
            db.session.commit()
            return "Registration Successful! Please <a href='/'>Login</a>"
        except Exception as e:
            db.session.rollback()
            print(f"CRITICAL REGISTRATION ERROR: {e}")
            return jsonify({"message": f"Error inserting data: {str(e)}"}), 500
    return render_template('register.html')

@app.route('/login', methods=['POST'])
def login():
    # .strip() removes accidental spaces at the start or end of the input
    uname = request.form.get('username').strip() if request.form.get('username') else None
    pword = request.form.get('password').strip() if request.form.get('password') else None
    
    print(f"--- DEBUG ATTEMPT ---")
    print(f"Typed Username: '{uname}'")
    print(f"Typed Password: '{pword}'")
    
    # This searches the 'sign_up' table for an exact match
    user = User.query.filter_by(username=uname, password=pword).first()
    
    if user:
        print("MATCH FOUND! Opening Camera...")
        proctoringAlgo() 
        return "Session Ended"
    else:
        print("LOGIN FAILED: No match in MySQL for these credentials.")
        return "Login credentials don't match our database."

# --- PROCTORING LOGIC (UNTOUCHED) ---

def faceCount_detection(faceCount):
    if faceCount > 1:
        time.sleep(5)
        remark = "Multiple faces has been detected."
        winsound.Beep(frequency, duration)
    elif faceCount == 0:
        remark = "No face has been detected."
        time.sleep(3)
        winsound.Beep(frequency, duration)
    else:
        remark = "Face detecting properly."
    return remark

def proctoringAlgo():
    blinkCount = 0
    while True:
        ret, frame = cam.read()
        if not ret: break
        record = []
        current_time = datetime.now().strftime("%H:%M:%S.%f")
        record.append(current_time)

        faceCount, faces = detectFace(frame)
        faceCount_detection(faceCount)

        if faceCount == 1:
            blinkStatus = isBlinking(faces, frame)
            if blinkStatus[2] == "Blink":
                blinkCount += 1
            
            eyeStatus = (gazeDetection(faces, frame))
            record.append(eyeStatus)
            record.append(mouthTrack(faces, frame))
            objectName = detectObject(frame)

            if len(objectName) > 1:
                time.sleep(4)
                winsound.Beep(frequency, duration)
                continue

            record.append(head_pose_detection(faces, frame))
        else:
            data_record.append(record)
            continue

        data_record.append(record)
        cv2.imshow('Frame', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cam.release()
    cv2.destroyAllWindows()
    
    activityVal = "\n".join(map(str, data_record))
    with open('activity.txt', 'w') as file:
        file.write(str(activityVal))

# --- START SERVER ---
if __name__ == '__main__':
    with app.app_context():
        db.create_all() 
    app.run(debug=True)