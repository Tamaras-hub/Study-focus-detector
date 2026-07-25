from src.config import MODEL_PATH
from ultralytics import YOLO

model = YOLO(MODEL_PATH)

def detectar_celular(frame):
    results = model(frame, classes=[67], conf=0.5) 
    hay_celular = len(results[0].boxes) > 0
    return results, hay_celular