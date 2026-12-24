"""仅探测本机工具，不联网安装。"""

import os
from pathlib import Path
import shutil


def executable(name):
    found = None if name == "browser" else shutil.which(name)
    if found or os.name != "nt":
        return found
    paths = {
        "inkscape": ["Inkscape/bin/inkscape.com", "Inkscape/bin/inkscape.exe"],
        "verilator": ["verilator/bin/verilator.exe"],
        "browser": [
            "Microsoft/Edge/Application/msedge.exe",
            "Google/Chrome/Application/chrome.exe",
        ],
    }
    for key in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        if key in os.environ:
            for rel in paths.get(name, ()):
                candidate = Path(os.environ[key]) / rel
                if candidate.is_file():
                    return str(candidate)
    return None


def timeout():
    return int(
        os.getenv("HDL2DIAGRAM_TIMEOUT", os.getenv("RTL2DIAGRAM_TIMEOUT", "180"))
    )
