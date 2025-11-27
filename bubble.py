# bubble.py
import os
from PySide6.QtWidgets import QLabel
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt

class BubbleWindow(QLabel):
    def __init__(self, open_chat_callback):
        super().__init__()

        self.open_chat_callback = open_chat_callback

        # Build correct path to the icon
        base = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(base, "ui", "assets", "icon.png")

        print("🔎 Loading bubble icon from:", icon_path)

        pix = QPixmap(icon_path)
        if pix.isNull():
            print("❌ ERROR: bubble.png NOT FOUND!")
        else:
            print("✅ Bubble icon loaded!")

        # Set bubble icon (scaled)
        self.setPixmap(pix.scaled(65, 65))
        self.resize(65, 65)

        # Transparent floating bubble
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.dragging = False

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.drag_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self.dragging:
            diff = event.globalPosition().toPoint() - self.drag_pos
            self.move(self.pos() + diff)
            self.drag_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        if self.dragging:
            self.dragging = False
            return

        # If not dragging → just clicked → open chat window
        self.open_chat_callback()
