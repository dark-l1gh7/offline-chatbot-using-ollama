# app.py
import os, sys, subprocess, time
import PySide6

# FORCE Qt plugin directory
qt_base = os.path.dirname(PySide6.__file__)
qt_plugins = os.path.join(qt_base, "plugins")
os.environ["QT_PLUGIN_PATH"] = qt_plugins
os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = os.path.join(qt_plugins, "platforms")

print("Qt plugins forced to:", os.environ["QT_PLUGIN_PATH"])
print("Platform plugins:", os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"])

from PySide6.QtWidgets import QApplication
from bubble import BubbleWindow
from chat_window import ChatWindow


# -------------------------------------------------------------------
# START BACKEND
# -------------------------------------------------------------------
def start_backend():
    backend_path = os.path.join(os.getcwd(), "backend", "server.py")

    subprocess.Popen(
        [sys.executable, backend_path],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        shell=False
    )

    time.sleep(1.5)  # Give FastAPI time to start


# -------------------------------------------------------------------
# DESKTOP APP MAIN
# -------------------------------------------------------------------
def run_app():
    app = QApplication(sys.argv)

    # Start backend server
    start_backend()

    # Create hidden chat window
    chat = ChatWindow()

    # Bubble → opens chat
    def open_chat():
        chat.show()

    bubble = BubbleWindow(open_chat)
    bubble.show()

    app.exec()


if __name__ == "__main__":
    run_app()
