import cv2 as cv

# ---------- Modelo ----------
MODEL_PATH = "models/yolov8n.pt"

# ---------- Recursos ----------
MEME_PATH = "assets/meme/gato_regaño.png"
SOUND_PATH = "assets/audio/vine-boom.mp3"

# ---------- Cámara ----------
CAMERA_INDEX = 0 #0:camara del computador, 1:camara usb, 2:camara 3

# ---------- Detección ----------
PHONE_CLASS = 67
HYSTERESIS = 1.5

# ---------- Meme ----------
MEME_SIZE = (150, 150)
MEME_POSITION = (450, 20)

# ---------- Texto ----------
TEXT_POSITION = (20, 50)
TEXT_FONT = cv.FONT_HERSHEY_SIMPLEX
TEXT_SCALE = 1
TEXT_COLOR = (255, 0, 255)
TEXT_THICKNESS = 3