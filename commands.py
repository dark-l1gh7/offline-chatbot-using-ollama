# backend/commands.py
import subprocess
from typing import Dict

SAFE_COMMANDS: Dict[str, list[str]] = {
    "open_notepad": ["notepad.exe"],
    "open_explorer": ["explorer.exe"],
    # adjust these paths if different on your system
    "open_chrome": [r"C:\Program Files\Google\Chrome\Application\chrome.exe"],
    "open_downloads": ["explorer.exe", "%USERPROFILE%\\Downloads"],
    "open_documents": ["explorer.exe", "%USERPROFILE%\\Documents"],
}


def run_safe_command(cmd_key: str) -> str:
    """
    Runs a whitelisted safe command by key.
    Returns a status message.
    """
    if cmd_key not in SAFE_COMMANDS:
        return f"[COMMAND ERROR] Unknown or not allowed command: {cmd_key}"

    try:
        subprocess.Popen(SAFE_COMMANDS[cmd_key], shell=False)
        return f"Executed: {cmd_key}"
    except Exception as e:
        return f"[COMMAND ERROR] Failed to run {cmd_key}: {e}"

