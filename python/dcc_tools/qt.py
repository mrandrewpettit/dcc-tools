"""Qt compatibility and OS helpers shared across all DCCs."""
import os
import platform
import subprocess
from pathlib import Path

# Try PySide6 first (newer), fall back to PySide2 for compatibility
try:
    from PySide6 import QtWidgets
    PYSIDE_MODULE = 'PySide6'
except ImportError:
    from PySide2 import QtWidgets
    PYSIDE_MODULE = 'PySide2'


def open_directory(path: Path, log_prefix: str = '[dcc_tools]') -> bool:
    """Open a directory in the system file explorer.

    Args:
        path: Directory path to open
        log_prefix: Prefix for log messages

    Returns:
        True if successful, False otherwise
    """
    try:
        system = platform.system()
        if system == 'Windows':
            os.startfile(str(path))
        elif system == 'Darwin':  # macOS
            subprocess.Popen(['open', str(path)])
        else:  # Linux
            subprocess.Popen(['xdg-open', str(path)])
        return True
    except Exception as e:
        print(f"{log_prefix} Failed to open directory: {e}")
        return False


__all__ = [
    'open_directory',
    'QtWidgets',
    'PYSIDE_MODULE',
]
