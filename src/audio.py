import pygame
from src.config import SOUND_PATH

pygame.mixer.init()
sonido = pygame.mixer.Sound(SOUND_PATH)

def reproducir_sonido():
    sonido.play()