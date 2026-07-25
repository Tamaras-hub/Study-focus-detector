
import time
from src.audio import reproducir_sonido
from src.config import HYSTERESIS

class StudySession:
    def __init__(self):
        self.celular_presente_pasado = False
        self.contador = 0
        self.ultimo_instante_detectado = 0

    def reiniciar(self):
        self.celular_presente_pasado = False
        self.contador = 0
        self.ultimo_instante_detectado = 0
           
    def actualizar_contador(self, celular_presente_actual):
        if celular_presente_actual:
            self.ultimo_instante_detectado = time.time()
            if self.celular_presente_pasado == False :
                self.contador += 1
                reproducir_sonido()
                self.celular_presente_pasado = True
        else:
            tiempo_transcurrido = time.time() - self.ultimo_instante_detectado
            if self.celular_presente_pasado == True and tiempo_transcurrido > HYSTERESIS:
                self.celular_presente_pasado = False

        return self.contador

