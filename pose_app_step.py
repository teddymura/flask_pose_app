from flask import Flask, render_template, Response, jsonify
import cv2
import mediapipe as mp
import numpy as np
import simpleaudio as sa
import csv
import os
from datetime import datetime
import sys
import platform
print("[DEBUG] pose_app_step5 module imported")
sys.stdout.flush()

app = Flask(__name__)

# Mediapipe Pose
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils
pose = mp_pose.Pose()

# カメラ設定（起動時に初期化します）
camera = None

# カウンター
counter = 0
stage = None

# 音声再生
def play_sound(filename):
    try:
        sa.WaveObject.from_wave_file(filename).play()
    except Exception as e:
        print("音声再生エラー:", e)

# CSV
CSV_FILE = "squat_history.csv"
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "count"])

# フレーム生成
def gen_frames():
    global counter, stage
    while True:
        success, frame = camera.read()
        if not success:
            break
        frame = cv2.flip(frame, 1)
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(image)
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        try:
            landmarks = results.pose_landmarks.landmark
            hip = [landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x,
                   landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y]
            knee = [landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].x,
                    landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].y]
            ankle = [landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].x,
                     landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].y]

            angle = np.degrees(
                np.arctan2(ankle[1]-knee[1], ankle[0]-knee[0]) -
                np.arctan2(hip[1]-knee[1], hip[0]-knee[0])
            )
            angle = abs(angle)
            if angle > 180.0:
                angle = 360 - angle

            if angle > 160:
                stage = "up"
            if angle < 90 and stage == "up":
                stage = "down"
                counter += 1
                print("スクワット回数:", counter)
                play_sound("static/sounds/up.wav")
                # CSVに記録
                with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), counter])

            cv2.putText(image, f"Angle: {int(angle)}", (50, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
            cv2.putText(image, f"Count: {counter}", (50, 140),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)

        except:
            pass

        if results.pose_landmarks:
            mp_drawing.draw_landmarks(
                image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(0,255,0), thickness=2, circle_radius=2),
                mp_drawing.DrawingSpec(color=(0,0,255), thickness=2, circle_radius=2)
            )

        ret, buffer = cv2.imencode('.jpg', image)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

# Flaskルート
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

# 履歴データ
@app.route('/history_data')
def history_data():
    data = []
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                data.append({"date": row["date"], "count": int(row["count"])})
    return jsonify(data)

if __name__ == "__main__":
    # 起動時診断情報出力
    try:
        print("Python:", sys.version.replace('\n', ' '))
        print("Platform:", platform.platform())
        try:
            print("OpenCV:", cv2.__version__)
        except Exception:
            print("OpenCV: import ok but no __version__")
        try:
            print("MediaPipe:", mp.__version__)
        except Exception:
            print("MediaPipe: バージョン情報取得失敗")
        # サウンドファイル存在確認
        sound_path = os.path.join(os.path.dirname(__file__), "static", "sounds", "up.wav")
        print("sound file exists:", os.path.exists(sound_path), sound_path)

        # カメラ初期化（1 を試し、ダメなら 0 を試す）
        for idx in (1, 0):
            cap = cv2.VideoCapture(idx)
            opened = cap.isOpened()
            print(f"try camera index {idx}: opened={opened}")
            if opened:
                camera = cap
                break
            else:
                try:
                    cap.release()
                except Exception:
                    pass

        if camera is None:
            print("警告: カメラが開けませんでした。カメラ無しでサーバーは起動しますが、映像は配信されません。")

    except Exception as e:
        print("起動時診断で例外が発生しました:", e)

    print("Flaskサーバー起動中…ブラウザで http://127.0.0.1:5000 にアクセス")
    try:
        app.run(host="0.0.0.0", debug=True)
    except Exception as e:
        print("Flask 実行中に例外が発生しました:", e)
