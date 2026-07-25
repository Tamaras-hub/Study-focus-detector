import time

class SessionTimer:
    def __init__(self):
        self.running = False
        self.started = False
        self.start_time = None
        self.paused_accum = 0
        self.pause_started_at = None

    def iniciar(self):
        self.running = True
        self.started = True
        self.start_time = time.time()
        self.paused_accum = 0

    def pausar(self):
        self.running = False
        self.pause_started_at = time.time()

    def reanudar(self):
        self.running = True
        self.paused_accum += time.time() - self.pause_started_at

    def terminar(self):
        self.running = False
        self.started = False
        return 0, 0, 0

    def tiempo_transcurrido(self):
        if not self.started:
            return 0, 0, 0
        elapsed = int(time.time() - self.start_time - self.paused_accum)
        return elapsed // 3600, (elapsed % 3600) // 60, elapsed % 60