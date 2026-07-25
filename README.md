<div align="center">

# 🌸 Study Focus Detector

**A desktop application that helps you stay focused while studying using Computer Vision and YOLOv8.**

Detects when you're using your phone during a study session, plays a warning sound, displays a meme, and removes one of your lives. Once all lives are gone, the session ends automatically.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-black?style=for-the-badge)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-5C3EE8?style=for-the-badge&logo=opencv)
![PyQt5](https://img.shields.io/badge/PyQt5-GUI-41CD52?style=for-the-badge&logo=qt)

</div>

# 📷 Interface

<p align="center">
<img src="docs/images/gui.png" width="900">
</p>

---

# ✨ Features

- 📷 Real-time phone detection using **YOLOv8n**
- ⏱️ Study session timer
- ⭐ Life system (5 lives by default)
- 🚨 Sound alert when a phone is detected
- 😂 Animated meme popup
- 🌸 Cherry Blossom inspired interface
- 📊 Live statistics panel
- 🧠 Detection hysteresis to avoid duplicate counts
- ▶️ Start, Pause, Resume and Stop controls

---

# 🧠 How it Works

The application follows this pipeline:

```text
          Webcam
             │
             ▼
     OpenCV Frame Capture
             │
             ▼
    YOLOv8 Phone Detection
             │
             ▼
   Detection Hysteresis Logic
             │
             ▼
      Session Controller
             │
 ┌───────────┼────────────┐
 │           │            │
 ▼           ▼            ▼
⭐ Lose     🔊 Sound     😂 Meme
Life        Alert        Popup
             │
             ▼
       GUI Update
```

---

# 🚀 Development Journey

This repository documents the complete development process of the application.

| Version | Description |
|----------|-------------|
| 01 | Webcam integration |
| 02 | Study timer implementation |
| 03 | YOLOv8 phone detection |
| 04 | Detection counter with hysteresis |
| 05 | First MVP |
| 06 | Initial desktop interface |
| 07 | Final integration and testing |
| ⭐ | Final Cherry Blossom version |

---

# 📹 Development Videos

The complete development history is available inside the `videos/` folder.

| Video | Description |
|--------|-------------|
| `01_webcam_funcionando.mp4` | Webcam integration |
| `02_cronometro_funcionando.mp4` | Session timer |
| `03_cajas.mp4` | Phone detection with YOLO |
| `04_contador.mp4` | Detection counter |
| `05_MVP_study_detector.mp4` | First MVP |
| `06_interfaz_basica.mp4` | Basic GUI |
| `07_prueba_final.mp4` | Final testing |
| `study_focus_detector.mp4` | Final application demo |

---

# 📁 Project Structure

```text
STUDY_FOCUS_DETECTOR/
│
├── assets/
│   ├── audio/
│   ├── fonts/
│   └── meme/
│
├── docs/
│   ├── demo.gif
│   └── images/
│       └── gui.png
│
├── models/
│   └── yolov8n.pt
│
├── src/
│   ├── audio.py
│   ├── camera.py
│   ├── config.py
│   ├── detector.py
│   ├── gui.py
│   ├── session.py
│   ├── storage.py
│   ├── timer.py
│   └── ui.py
│
├── videos/
│
├── main.py
├── requirements.txt
└── README.md
```

---

# ⚙️ Architecture

| Module | Responsibility |
|----------|----------------|
| `camera.py` | Webcam capture |
| `detector.py` | YOLO inference |
| `session.py` | Detection counting and hysteresis |
| `timer.py` | Session timer |
| `audio.py` | Plays warning sound |
| `ui.py` | Draws bounding boxes |
| `gui.py` | Desktop interface |
| `storage.py` | Session persistence |
| `config.py` | Centralized configuration |

---

# 🛠 Requirements

- Python 3.10+
- Webcam
- Windows / Linux / macOS

Main libraries:

- ultralytics
- torch
- torchvision
- opencv-python
- PyQt5
- pygame-ce
- numpy
- pillow
- matplotlib
- psutil

---

# 🚀 Installation

Clone the repository

```bash
git clone https://github.com/your-username/study-focus-detector.git

cd study-focus-detector
```

Create a virtual environment

```bash
python -m venv venv
```

Activate it

Windows

```bash
venv\Scripts\activate
```

Linux/macOS

```bash
source venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Download the YOLO model

Place

```
models/yolov8n.pt
```

inside the models folder.

---

# ▶️ Usage

Run the application

```bash
python main.py
```

Workflow:

1. Press **Start**
2. The webcam starts capturing frames.
3. YOLO detects phones in real time.
4. Every new detection

- ⭐ Removes one life
- 🔊 Plays a sound
- 😂 Shows the warning meme

5. The session automatically ends after losing all lives.

---

# ⚙️ Configuration

Most parameters can be modified inside

```
src/config.py
```

| Variable | Description |
|----------|-------------|
| MODEL_PATH | YOLO model path |
| CAMERA_INDEX | Webcam index |
| PHONE_CLASS | COCO class (67) |
| CONFIDENCE_THRESHOLD | Detection confidence |
| HYSTERESIS | Cooldown between detections |
| MAX_STRIKES | Number of lives |
| MEME_PATH | Meme image |
| SOUND_PATH | Warning sound |

---

# 🧠 Detection Logic

The application only counts **new** phone appearances.

Without hysteresis, the phone would be detected every frame, producing dozens of repeated detections.

Instead, the application waits a configurable cooldown before allowing another count.

```text
Phone Appears
      │
      ▼
First Detection
      │
      ▼
Counter +1
      │
      ▼
Ignore detections while phone remains visible
      │
      ▼
Phone disappears
      │
      ▼
Wait HYSTERESIS seconds
      │
      ▼
Ready for another detection
```

---

# 🌸 User Interface

The interface is inspired by the **Cherry Blossom** aesthetic.

Features include:

- Rounded cards
- Pink color palette
- Animated sakura petals
- Modern dashboard
- Live webcam feed
- Animated notifications

---

# 🔮 Future Improvements

- 📈 Session history
- 📊 Productivity charts
- ☁️ Cloud synchronization
- 🏆 Achievement system
- 🎵 Custom sounds
- 🤖 Face & posture detection
- 📱 Mobile companion application

---

<div align="center">

### ⭐ If you like this project, consider giving it a star!

Made with ❤️ using Python, YOLOv8 and Computer Vision.

</div>
