"""Open the "select folder" window and print the chosen path; nothing when it was closed.

folder_picker.py runs this in its own process, because Tk needs a process's main thread.
"""

import sys
import tkinter
from pathlib import Path
from tkinter import filedialog


def main(start: str) -> None:
    window = tkinter.Tk()
    window.withdraw()  # only the dialog is wanted
    window.attributes("-topmost", True)  # in front of the browser
    options = {"parent": window, "title": "Select the project folder", "mustexist": True}
    if start and Path(start).is_dir():
        options["initialdir"] = start
    try:
        chosen = filedialog.askdirectory(**options)
    finally:
        window.destroy()
    sys.stdout.buffer.write(str(chosen or "").encode("utf-8"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
