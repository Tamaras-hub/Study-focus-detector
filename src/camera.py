import cv2 as cv
from src.config import CAMERA_INDEX



def abrir_camara():
    cap = cv.VideoCapture(CAMERA_INDEX) 
    if not cap.isOpened():
        raise Exception("No se pudo acceder a la cámara.")
    return cap

def capturar_frame(cap):
    ret, frame = cap.read() #ret: booleano que indica si se capturo el frame, frame: contiene la imagen en forma de arreglo numpy
    if not ret:
        raise Exception("No se pudo tomar el frame")
    return frame

def liberar_camara(cap):
    cap.release()