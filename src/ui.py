import cv2 as cv
from src.config import MEME_PATH
from src.config import TEXT_POSITION, TEXT_FONT, TEXT_SCALE, TEXT_COLOR, TEXT_THICKNESS
from src.config import MEME_SIZE, MEME_POSITION

meme= cv.imread(MEME_PATH)
meme = cv.resize(meme, (MEME_SIZE[0], MEME_SIZE[1]))
h,w=meme.shape[:2]

x_offset = MEME_POSITION[0]
y_offset = MEME_POSITION[1]


def dibujar_cajas(results, frame):
    for box in results[0].boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0]) #para convertir a enteros las coordenadas de la caja delimitadora
        cv.rectangle(frame,
             (x1, y1),
             (x2, y2),
             (108, 51, 214),
             2) #coordenadas, color, grosor
        cv.putText(frame,
           "CELULAR",
           (x1, y1-10),
           cv.FONT_HERSHEY_SIMPLEX,
           0.8,
           (108, 51, 214),
           2)

def dibujar_meme(frame, celular_presente_actual):
        if celular_presente_actual:
            frame[y_offset:y_offset+h, x_offset:x_offset+w] = meme

def dibujar_texto(frame, horas, minutos, segundos, contador):
    texto_tiempo = (f'''TIEMPO: {horas:02d}: {minutos:02d}: {segundos:02d}''')
    texto_contador = (f'''  CELULARES DETECTADOS: {contador}''')
    #se agrega el texto al frame
    cv.putText(frame, texto_tiempo, TEXT_POSITION, TEXT_FONT, TEXT_SCALE, TEXT_COLOR, TEXT_THICKNESS)
    cv.putText(frame, texto_contador, (10, 80), TEXT_FONT, TEXT_SCALE, TEXT_COLOR, TEXT_THICKNESS)