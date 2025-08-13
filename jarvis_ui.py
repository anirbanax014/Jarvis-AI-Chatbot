import sys
import threading
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout
from PyQt5.QtGui import QMovie, QFont
from PyQt5.QtCore import Qt
import main  # uses the thread-safe speak() above

class JarvisUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Jarvis Voice Assistant")
        self.setGeometry(360, 200, 520, 560)
        self.setStyleSheet("background:#0d1b2a; color:#e0e6ed;")

        self.is_listening = False
        self.muted = False

        # ---- Avatar ----
        self.face = QLabel(alignment=Qt.AlignCenter)
        self.movie = QMovie("jarvis_face.gif")  # put your GIF here
        self.movie.setCacheMode(QMovie.CacheAll)
        self.movie.setSpeed(90)
        self.face.setMovie(self.movie)
        self.movie.start()

        # ---- Buttons ----
        self.talk_btn = QPushButton("🎤 Talk")
        self.talk_btn.setCheckable(True)
        self.talk_btn.clicked.connect(self.toggle_listening)
        self.talk_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.talk_btn.setStyleSheet(self.btn_css("#2ecc71", "#27ae60"))  # green

        self.mute_btn = QPushButton("🔇 Mute")
        self.mute_btn.setCheckable(True)
        self.mute_btn.clicked.connect(self.toggle_mute)
        self.mute_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.mute_btn.setStyleSheet(self.btn_css("#e74c3c", "#c0392b"))  # red

        buttons = QHBoxLayout()
        buttons.addWidget(self.talk_btn)
        buttons.addWidget(self.mute_btn)

        layout = QVBoxLayout(self)
        layout.addWidget(self.face)
        layout.addLayout(buttons)

    def btn_css(self, base, hover):
        return f"""
        QPushButton {{
            background: {base};
            color: white;
            border: none;
            border-radius: 12px;
            padding: 12px 16px;
        }}
        QPushButton:hover {{ background: {hover}; }}
        QPushButton:checked {{ background: #3498db; }}
        """

    def toggle_listening(self):
        if self.talk_btn.isChecked():
            self.is_listening = True
            self.talk_btn.setText("🛑 Stop")
            threading.Thread(target=self.listen_loop, daemon=True).start()
        else:
            self.is_listening = False
            self.talk_btn.setText("🎤 Talk")

    def toggle_mute(self):
        self.muted = not self.muted
        main.set_muted(self.muted)
        self.mute_btn.setText("🔊 Unmute" if self.muted else "🔇 Mute")

    def listen_loop(self):
        """Run recognition in a background thread; UI stays responsive."""
        while self.is_listening:
            cmd = main.takeCommand()
            if not self.is_listening:
                break
            if cmd:
                main.process_command(cmd)

    def closeEvent(self, event):
        # Make sure TTS thread shuts down when the window closes
        try:
            main.shutdown()
        except Exception:
            pass
        super().closeEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = JarvisUI()
    w.show()
    sys.exit(app.exec_())
