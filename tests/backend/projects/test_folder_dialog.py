"""The script that opens the "select folder" window (the window itself is replaced)."""

import pytest

from backend.services.projects import folder_dialog


@pytest.fixture
def window(monkeypatch):
    seen = {"closed": False}

    class Window:
        def withdraw(self):
            seen["hidden"] = True

        def attributes(self, name, value):
            seen[name] = value

        def destroy(self):
            seen["closed"] = True

    def ask(**options):
        seen["options"] = options
        return seen["answer"]

    monkeypatch.setattr(folder_dialog.tkinter, "Tk", Window)
    monkeypatch.setattr(folder_dialog.filedialog, "askdirectory", ask)
    return seen


def test_it_prints_the_chosen_folder(window, capsysbinary, tmp_path):
    window["answer"] = "C:/code/Zoë"
    folder_dialog.main(str(tmp_path))
    assert capsysbinary.readouterr().out == "C:/code/Zoë".encode()
    assert window["options"]["initialdir"] == str(tmp_path)
    assert window["hidden"] and window["-topmost"] and window["closed"]


@pytest.mark.parametrize("answer", ["", ()])
def test_a_closed_window_prints_nothing(window, capsysbinary, answer):
    window["answer"] = answer
    folder_dialog.main("no-such-folder")
    assert capsysbinary.readouterr().out == b""
    assert "initialdir" not in window["options"]
