# 🏋️‍♂️ Flask Pose App - Squat Counter with Sound & History

This project is a **Flask + MediaPipe + OpenCV** web application  
that detects squats using your webcam, counts repetitions,  
plays a sound when a squat is completed, and records your workout history automatically.

---

## 🚀 Features

✅ **Real-time Pose Detection** – detects body movement via webcam  
✅ **Squat Counter** – counts each full squat  
✅ **Audio Feedback** – plays a sound when a correct squat is detected  
✅ **History Graph** – displays your past squat counts in a graph  
✅ **Automatic CSV Logging** – saves results to `squat_history.csv`  

---

## 🖥️ Demo

When you run the app, open your browser at:  
👉 [http://127.0.0.1:5000](http://127.0.0.1:5000)

| Page | Description |
|------|--------------|
| `/` | Real-time squat detection & counting |
| `/history` | View squat count history and graph |

---

## 📂 Folder Structure

squat3/
├── pose_app_step.py # Main Flask app
├── requirements.txt # Required packages
├── .gitignore
├── templates/
│ ├── index.html # Main detection page
│ └── history.html # History and graph page
├── static/
│ ├── sounds/up.wav # Sound effect
│ ├── history.json # Auto-generated
│ └── (other assets)
└── squat_history.csv # Auto-generated log file
