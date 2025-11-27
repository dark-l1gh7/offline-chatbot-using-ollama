from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtCore import Qt, QUrl
import os

class ChatWindow(QWebEngineView):
    def __init__(self):
        super().__init__()

        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Tool
        )

        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setStyleSheet("background: transparent;")

        # Load your frontend file directly
        index_path = os.path.abspath("ui/index.html")
        self.load(QUrl.fromLocalFile(index_path))

        self.resize(900, 700)
