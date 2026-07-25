"""
gui.py — Interfaz cherry blossom para Study Focus Detector
Reemplaza el cv.imshow() clásico por una ventana PyQt5 con:
  - Feed de cámara enmarcado
  - Panel de stats (tiempo + contador) estilo tarjetas
  - Pétalos de sakura cayendo (decoración animada)
  - Popup animado con el meme cuando se detecta el celular
 
No modifica camera.py / detector.py / timer.py / session.py / config.py:
solo los importa y usa, igual que main.py.
"""
 
import sys
import time
from src.detector import detectar_celular
from src.timer import SessionTimer  

import random
import cv2 as cv
 
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QFrame, QGraphicsOpacityEffect, QDialog, QPushButton
)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint
from PyQt5.QtGui import QImage, QPixmap, QFont, QPainter, QColor, QBrush, QFontDatabase
 
from src.camera import abrir_camara, capturar_frame, liberar_camara
from src.ui import dibujar_cajas          # seguimos usando las cajas verdes de detección
from src.session import StudySession
from src.config import MEME_PATH
 
 
# ------------------------------------------------------------------
#  PALETA CHERRY BLOSSOM
# ------------------------------------------------------------------
BG_GRADIENT   = "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #fff0f5, stop:1 #ffd9e8)"
PANEL_BG      = "#fff5f8"
PINK_DARK     = "#d6336c"
PINK_MEDIUM   = "#f78fb3"
PINK_LIGHT    = "#ffe3ec"
WHITE_SOFT    = "#fffafc"
BORDER_PINK   = "#f4b8cf"
FONT_FAMILY   = "Comic Sans MS"   # cae a una fuente redondeada disponible en el sistema
MAX_STRIKES = 5
 
 
# ------------------------------------------------------------------
#  PÉTALOS DE SAKURA ANIMADOS (decoración de fondo)
# ------------------------------------------------------------------
class PetalOverlay(QWidget):
    """Widget transparente que dibuja pétalos cayendo encima de todo."""
 
    def __init__(self, parent=None, n_petals=30):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.petals = [self._new_petal() for _ in range(n_petals)]
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(33)  # ~30 fps

 
    def _new_petal(self, y=None):
        return {
            "x": random.uniform(0, 1),
            "y": y if y is not None else random.uniform(-1, 0),
            "size": random.uniform(6, 14),
            "speed": random.uniform(0.0015, 0.004),
            "drift": random.uniform(-0.001, 0.001),
            "angle": random.uniform(0, 360),
            "spin": random.uniform(-2, 2),
        }
 
    def _tick(self):
        for p in self.petals:
            p["y"] += p["speed"]
            p["x"] += p["drift"]
            p["angle"] += p["spin"]
            if p["y"] > 1.05:
                p.update(self._new_petal(y=-0.05))
        self.update()
 
    def paintEvent(self, event):
        if not self.width() or not self.height():
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)
        for p in self.petals:
            painter.save()
            cx = p["x"] * self.width()
            cy = p["y"] * self.height()
            painter.translate(cx, cy)
            painter.rotate(p["angle"])
            painter.setBrush(QBrush(QColor(255, 182, 208, 190)))
            s = p["size"]
            painter.drawEllipse(int(-s / 2), int(-s / 3), int(s), int(s * 0.7))
            painter.restore()
        painter.end()
 
 
# ------------------------------------------------------------------
#  TARJETA DE ESTADÍSTICA (tiempo / contador)
# ------------------------------------------------------------------
class StatCard(QFrame):
    def __init__(self, title, value="--"):
        super().__init__()
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {WHITE_SOFT};
                border: 2px solid {BORDER_PINK};
                border-radius: 18px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(4)
 
        top = QHBoxLayout()
        #emoji_lbl = QLabel(emoji)
        #emoji_lbl.setStyleSheet("font-size: 22px; border: none;")
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(f"""
            color: {PINK_DARK}; font-weight: bold; font-size: 13px;
            border: none; letter-spacing: 1px;
        """)
        title_lbl.setFont(QFont(FONT_FAMILY, 10))
        #top.addWidget(emoji_lbl)
        top.addWidget(title_lbl)
        top.addStretch()
 
        self.value_lbl = QLabel(value)
        self.value_lbl.setStyleSheet(f"color: {PINK_MEDIUM}; border: none;")
        self.value_lbl.setFont(QFont(FONT_FAMILY, 20, QFont.Bold))
 
        layout.addLayout(top)
        layout.addWidget(self.value_lbl)
 
    def set_value(self, value):
        self.value_lbl.setText(value)
 
# ------------------------------------------------------------------
#  BARRA DE ESTRELLAS (vidas restantes)
# ------------------------------------------------------------------
class StarsBar(QWidget):
    def __init__(self, max_stars=5, parent=None):
        super().__init__(parent)
        self.max_stars = max_stars
        self.effects = []
        self._anims = []   # guardamos referencias para que no se borren solas

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        layout.setAlignment(Qt.AlignCenter)

        for _ in range(max_stars):
            lbl = QLabel("⭐")
            lbl.setFont(QFont(FONT_FAMILY, 16))     # <-- más chico que antes (16 en vez de 26)
            lbl.setStyleSheet("border: none;")

            effect = QGraphicsOpacityEffect(lbl)
            effect.setOpacity(0.5)
            lbl.setGraphicsEffect(effect)

            self.effects.append(effect)
            layout.addWidget(lbl)

    def set_used(self, contador):
        contador = min(contador, self.max_stars)
        for i, effect in enumerate(self.effects):
            objetivo = 0.2 if i < contador else 1.0   # <-- opacas (0.15) en vez de corazón negro
            if abs(effect.opacity() - objetivo) < 0.01:
                continue   # ya está en el estado correcto, no animar de nuevo

            anim = QPropertyAnimation(effect, b"opacity")
            anim.setDuration(400)
            anim.setStartValue(effect.opacity())
            anim.setEndValue(objetivo)
            anim.setEasingCurve(QEasingCurve.OutQuad)
            anim.finished.connect(lambda a=anim: self._anims.remove(a) if a in self._anims else None)
            self._anims.append(anim)
            anim.start()
# ------------------------------------------------------------------
#  POPUP ANIMADO DEL MEME
# ------------------------------------------------------------------
class MemePopup(QDialog):
    def __init__(self, meme_path, parent=None):
        super().__init__(parent, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setModal(False)
 
        container = QFrame(self)
        container.setStyleSheet(f"""
            QFrame {{
                background-color: {WHITE_SOFT};
                border: 4px solid {PINK_DARK};
                border-radius: 24px;
            }}
        """)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(container)
 
        inner = QVBoxLayout(container)
        inner.setContentsMargins(16, 16, 16, 16)
 
        #caption = QLabel("🌸 ¡TE ATRAPÉ USANDO EL CEL! 🌸")
        #caption.setAlignment(Qt.AlignCenter)
        #caption.setStyleSheet(f"color: {PINK_DARK}; border: none;")
        #caption.setFont(QFont(FONT_FAMILY, 13, QFont.Bold))
 
        img_lbl = QLabel()
        pix = QPixmap(meme_path)
        if not pix.isNull():
            pix = pix.scaled(280, 280, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            img_lbl.setPixmap(pix)
        img_lbl.setAlignment(Qt.AlignCenter)
        img_lbl.setStyleSheet("border: none;")
 
        #inner.addWidget(caption)
        inner.addWidget(img_lbl)
 
        self.resize(320, 340)
 
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.anim.setDuration(300)
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(2.0)
        self.anim.setEasingCurve(QEasingCurve.OutBack)
 
    def show_at(self, global_pos: QPoint):
        self.move(global_pos)
        self.show()
        self.anim.stop()
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.start()
 
    def fade_close(self):
        self.anim.stop()
        self.anim.setStartValue(1.0)
        self.anim.setEndValue(0.0)
        self.anim.finished.connect(self.hide)
        self.anim.start()
 
 
# ------------------------------------------------------------------
#  VENTANA PRINCIPAL
# ------------------------------------------------------------------
class StudyFocusWindow(QWidget):
    def __init__(self, titulo_font_family=FONT_FAMILY):
        super().__init__()
        self.titulo_font_family = titulo_font_family
        self.setWindowTitle("🌸 Study Focus Detector 🌸")
        self.resize(980, 620)
        self.setStyleSheet(f"QWidget#root {{ background: {BG_GRADIENT}; }}")
        self.setObjectName("root")
 
        self.cap = abrir_camara()
        self.study_session = StudySession()
        self._meme_visible = False
        self._finished = False
 
        self._build_ui()
 
        self.petals = PetalOverlay(self)
        self.petals.setGeometry(self.rect())
 
        self.meme_popup = MemePopup(MEME_PATH, self)
 
        self.frame_timer = QTimer(self)
        self.frame_timer.timeout.connect(self._update_frame)
        self.frame_timer.start(30)
        self.session_timer = SessionTimer()

    def _update_stars(self, contador):
        self.stars_bar.set_used(contador)
 
    # ---------------- UI layout ----------------
    def _build_ui(self):
        root_layout = QHBoxLayout(self)
        root_layout.setContentsMargins(20, 20, 20, 20)
        root_layout.setSpacing(20)
 
        # --- Panel de video ---
        video_frame = QFrame()
        video_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {WHITE_SOFT};
                border: 5px solid {PINK_DARK};
                border-radius: 26px;
            }}
        """)
        video_layout = QVBoxLayout(video_frame)
        video_layout.setContentsMargins(14, 14, 14, 14)
 
        title_lbl = QLabel("🌸 time to lock in 🌸")
        title_lbl.setAlignment(Qt.AlignCenter)
        title_lbl.setStyleSheet(f"color: {PINK_DARK}; border: none;")
        title_lbl.setFont(QFont(self.titulo_font_family, 27, QFont.Bold))
 
        self.video_lbl = QLabel()
        self.video_lbl.setAlignment(Qt.AlignCenter)
        self.video_lbl.setStyleSheet(f"""
            background-color: {PINK_LIGHT};
            border-radius: 18px;
            border: none;
        """)
        self.video_lbl.setMinimumSize(640, 480)
 
        video_layout.addWidget(title_lbl)
        video_layout.addWidget(self.video_lbl)
 
        # --- Panel lateral de stats ---
        side_panel = QFrame()
        side_panel.setFixedWidth(240)
        side_panel.setStyleSheet(f"""
            QFrame {{
                background-color: {PANEL_BG};
                border: 3px solid {BORDER_PINK};
                border-radius: 24px;
            }}
        """)
        side_layout = QVBoxLayout(side_panel)
        side_layout.setContentsMargins(16, 24, 16, 24)
        side_layout.setSpacing(18)

        header = QLabel("Stats")
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet(f"color: {PINK_DARK}; border: none;")
        header.setFont(QFont(FONT_FAMILY, 15, QFont.Bold))
 
        self.time_card = StatCard("TIEMPO DE SESIÓN", "00:00:00")
        self.count_card = StatCard("VECES DETECTADO", "0")

        buttons_row = QHBoxLayout()

        self.btn_start = QPushButton("start")
        self.btn_pause = QPushButton("pause")
        self.btn_stop = QPushButton("stop")
        for btn in (self.btn_start, self.btn_pause, self.btn_stop):
             btn.setStyleSheet(f"""
                               QPushButton {{
                               background-color: {PINK_MEDIUM};
                               color: white;
                               border-radius: 12px;
                               padding: 8px;
                               font-weight: bold;
                               }}
                            QPushButton:hover {{ background-color: {PINK_DARK}; }}
                            QPushButton:disabled {{ background-color: #e8c3d0; color: #f5e6ee; }}""")

        self.btn_pause.setEnabled(False)
        self.btn_stop.setEnabled(False)

        self.btn_start.clicked.connect(self.iniciar_sesion)
        self.btn_pause.clicked.connect(self.pausar_sesion)
        self.btn_stop.clicked.connect(self.terminar_sesion)

        buttons_row.addWidget(self.btn_start)
        buttons_row.addWidget(self.btn_pause)
        buttons_row.addWidget(self.btn_stop)

        side_layout.addLayout(buttons_row)
   
 
        self.stars_bar = StarsBar(MAX_STRIKES)

        side_layout.addStretch(2)

        side_layout.addWidget(header)
        side_layout.addWidget(self.time_card)
        side_layout.addWidget(self.count_card)
        side_layout.addStretch()
        side_layout.addWidget(self.stars_bar, alignment=Qt.AlignCenter)   

        side_layout.addStretch(2)
    
        root_layout.addWidget(video_frame, stretch=3)
        root_layout.addWidget(side_panel, stretch=1)
       
 
    # ---------------- loop principal ----------------
    def _update_frame(self):
        frame = capturar_frame(self.cap)
        if frame is None:
            return
        
        
        if not self.session_timer.started:
            mensaje = "¡Sesión terminada!" if self._finished else "🌸 Presiona start\npara comenzar 🌸"
            self._show_placeholder(mensaje)
            return

        if not self.session_timer.running:
            self._show_placeholder("En pausa...\n¡sigue estudiando! ☕")
            return


 
        results, celular_presente = detectar_celular(frame)
        horas, minutos, segundos = self.session_timer.tiempo_transcurrido()
        contador = self.study_session.actualizar_contador(celular_presente)
 
        # cajas verdes de detección (reutilizamos tu lógica de ui.py)
        dibujar_cajas(results, frame)
 
        # actualizar tarjetas de stats
        self.time_card.set_value(f"{horas:02d}:{minutos:02d}:{segundos:02d}")
        self.count_card.set_value(str(contador))
 
        if celular_presente:
            self._update_stars(contador)

            if contador >= MAX_STRIKES and self.session_timer.running:
                self.terminar_sesion()
                return
            if not self._meme_visible:
                self._show_meme_popup()
        else:
            if self._meme_visible:
                self.meme_popup.fade_close()
                self._meme_visible = False
 
        # mostrar frame en el QLabel (sin el meme quemado en el frame,
        # ahora vive en su propio popup)
        frame_rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
        h, w, ch = frame_rgb.shape
        qimg = QImage(frame_rgb.data, w, h, ch * w, QImage.Format_RGB888)
        pix = QPixmap.fromImage(qimg).scaled(
            self.video_lbl.width(), self.video_lbl.height(),
            Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.video_lbl.setPixmap(pix)
 
    def _show_meme_popup(self):
        self._meme_visible = True
        global_pos = self.video_lbl.mapToGlobal(QPoint(
            (self.video_lbl.width() - 320) // 2,
            (self.video_lbl.height() - 340) // 2,
        ))
        self.meme_popup.show_at(global_pos)

    #-------------------------------- botones de control ----------------
    def iniciar_sesion(self):
        self.session_timer.iniciar()  
        self.btn_start.setEnabled(False)
        self.btn_pause.setEnabled(True)
        self._finished = False
        self._update_stars(0)  
        self.btn_stop.setEnabled(True)

    def pausar_sesion(self):
        if self.session_timer.running:
            self.session_timer.pausar()
            self.btn_pause.setText("resume")
        else:
            self.session_timer.reanudar()
            self.btn_pause.setText("pause")

    def terminar_sesion(self):
        self.session_timer.terminar()
        self.btn_start.setEnabled(True)
        self.btn_pause.setEnabled(False)
        self.btn_stop.setEnabled(False)
        self.btn_pause.setText("pause")
        self.study_session.reiniciar()
        self._finished = True
        self.time_card.set_value("00:00:00")
        self.count_card.set_value("0")
    
    def _show_placeholder(self, message):
        self.video_lbl.setPixmap(QPixmap())   # limpia la imagen de cámara
        self.video_lbl.setText(message)
        self.video_lbl.setWordWrap(True)
        self.video_lbl.setStyleSheet(f"""
        font-family: {FONT_FAMILY};
        background-color: {PINK_LIGHT};
        border-radius: 18px;
        border: none;
        color: {PINK_DARK};
        font-size: 22px;
        font-weight: bold;
    """)
 
    # ---------------- eventos de ventana ----------------
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.petals.setGeometry(self.rect())
 
    def closeEvent(self, event):
        self.frame_timer.stop()
        liberar_camara(self.cap)
        event.accept()
 
 
def run_gui():
    app = QApplication(sys.argv)
    font_id = QFontDatabase.addApplicationFont("assets/fonts/BlackAndWhitePicture-Regular.ttf")
    if font_id == -1:
        print("⚠️ No se pudo cargar la fuente, revisa la ruta del archivo")
        titulo_font_family = FONT_FAMILY  # usa la de respaldo
    else:
        titulo_font_family = QFontDatabase.applicationFontFamilies(font_id)[0]
    window = StudyFocusWindow(titulo_font_family)
    window.show()
    sys.exit(app.exec_())
 
 
if __name__ == "__main__":
    run_gui()