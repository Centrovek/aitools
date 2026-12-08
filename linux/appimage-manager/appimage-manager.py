#!/usr/bin/env python3
"""AppImage Manager — a window for appimage-install.sh.

Shows the AppImages installed under /opt, and lets you install new ones, update,
roll back, remove, launch them, and edit their menu shortcuts and icons.
All changes go through appimage-install.sh (next to this file), which asks for
your password with a graphical prompt when it needs root.
"""
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import QProcess, QProcessEnvironment, QSize, Qt, QUrl
from PyQt6.QtGui import QAction, QDesktopServices, QIcon, QPixmap
from PyQt6.QtWidgets import (
    QApplication, QCheckBox, QFileDialog, QFormLayout, QGroupBox, QHBoxLayout,
    QLabel, QLineEdit, QListWidget, QListWidgetItem, QMainWindow, QMessageBox,
    QPlainTextEdit, QPushButton, QSplitter, QToolBar, QVBoxLayout, QWidget,
)

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "appimage-install.sh"
OPT = Path(os.environ.get("AI_OPT", "/opt"))
APPS = Path(os.environ.get("AI_APPS", "/usr/share/applications"))
MARK = ".appimage-install"
DESKTOP_DIR = Path(subprocess.run(["xdg-user-dir", "DESKTOP"], capture_output=True, text=True).stdout.strip()
                   or Path.home() / "Desktop") if shutil.which("xdg-user-dir") else Path.home() / "Desktop"


def find_askpass():
    """A program sudo -A can use to ask for the password in a window."""
    if os.environ.get("SUDO_ASKPASS"):
        return os.environ["SUDO_ASKPASS"]
    for p in ("/usr/bin/ksshaskpass", "/usr/lib/ssh/ksshaskpass", "/usr/lib/ssh/ssh-askpass",
              "/usr/bin/ssh-askpass", "/usr/lib/seahorse/ssh-askpass"):
        if os.access(p, os.X_OK):
            return p
    for tool, cmd in (("kdialog", 'kdialog --title "AppImage Manager" --password "$1"'),
                      ("zenity", 'zenity --password --title="$1"')):
        if shutil.which(tool):
            path = Path(tempfile.gettempdir()) / f"appimage-manager-askpass-{os.getuid()}.sh"
            path.write_text(f"#!/bin/sh\nexec {cmd}\n")
            path.chmod(0o700)
            return str(path)
    return None


class DesktopFile:
    """Reads and writes a .desktop file, keeping keys and sections it doesn't touch."""

    def __init__(self, path):
        self.path = Path(path)
        self.lines = self.path.read_text().splitlines() if self.path.exists() else ["[Desktop Entry]"]

    def _main_range(self):
        start = next((i for i, l in enumerate(self.lines) if l.strip() == "[Desktop Entry]"), None)
        if start is None:
            self.lines.insert(0, "[Desktop Entry]")
            start = 0
        end = next((i for i in range(start + 1, len(self.lines)) if self.lines[i].startswith("[")), len(self.lines))
        return start, end

    def get(self, key, default=""):
        s, e = self._main_range()
        for l in self.lines[s + 1:e]:
            if l.startswith(key + "="):
                return l.split("=", 1)[1]
        return default

    def set(self, key, value):
        s, e = self._main_range()
        for i in range(s + 1, e):
            if self.lines[i].startswith(key + "="):
                if value == "":
                    del self.lines[i]
                else:
                    self.lines[i] = f"{key}={value}"
                return
        if value != "":
            # insert before trailing blank lines of the section
            while e > s + 1 and not self.lines[e - 1].strip():
                e -= 1
            self.lines.insert(e, f"{key}={value}")

    def text(self):
        return "\n".join(self.lines) + "\n"


class App:
    def __init__(self, folder):
        self.folder = folder
        self.name = folder.name
        self.appimage = folder / f"{self.name}.AppImage"
        self.old = folder / f"{self.name}.AppImage.old"
        self.desktop_path = APPS / f"appimage-{self.name}.desktop"
        self.desktop = DesktopFile(self.desktop_path)
        icons = sorted(folder.glob("icon.*"))
        self.icon = icons[0] if icons else None

    @property
    def title(self):
        return self.desktop.get("Name") or self.name

    @property
    def installed(self):
        try:
            return datetime.fromtimestamp(self.appimage.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
        except OSError:
            return "?"

    def size_mb(self):
        try:
            return self.appimage.stat().st_size / 1e6
        except OSError:
            return 0


def installed_apps():
    if not OPT.is_dir():
        return []
    return sorted((App(d) for d in OPT.iterdir() if (d / MARK).is_file()), key=lambda a: a.title.lower())


def split_exec(exec_line, appimage):
    """'"/opt/x/x.AppImage" --foo %U' -> ('--foo', '%U')"""
    try:
        parts = shlex.split(exec_line)
    except ValueError:
        return "", "%U"
    if parts and parts[0] == str(appimage):
        parts = parts[1:]
    codes = [p for p in parts if p in ("%U", "%u", "%F", "%f")]
    extra = [p for p in parts if p not in codes]
    return shlex.join(extra), (codes[0] if codes else "%U")


class Main(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AppImage Manager")
        self.setWindowIcon(QIcon.fromTheme("application-x-executable"))
        self.resize(980, 640)
        self.setAcceptDrops(True)
        self.askpass = find_askpass()
        self.proc = None
        self.apps = []

        # Toolbar
        tb = QToolBar()
        tb.setIconSize(QSize(20, 20))
        tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.addToolBar(tb)

        def act(text, icon, slot, tip=""):
            a = QAction(QIcon.fromTheme(icon), text, self)
            a.triggered.connect(slot)
            a.setToolTip(tip or text)
            tb.addAction(a)
            return a

        act("Install AppImage…", "list-add", self.install_new, "Install a new AppImage (or drop one on the window)")
        tb.addSeparator()
        self.a_update = act("Update…", "system-software-update", self.update_selected,
                            "Replace the selected app with a newer AppImage")
        self.a_rollback = act("Roll back", "edit-undo", self.rollback_selected, "Go back to the previous version")
        self.a_remove = act("Remove", "edit-delete", self.remove_selected)
        tb.addSeparator()
        self.a_launch = act("Launch", "media-playback-start", self.launch_selected)
        self.a_folder = act("Open folder", "folder-open", self.open_folder)
        tb.addSeparator()
        act("Refresh", "view-refresh", self.refresh)
        act("Add to app menu", "bookmark-new", self.add_self_to_menu, "Add AppImage Manager itself to your app menu")

        # Left: list of apps
        self.list = QListWidget()
        self.list.setIconSize(QSize(40, 40))
        self.list.setSpacing(2)
        self.list.currentRowChanged.connect(self.show_details)

        # Right: details and shortcut editor
        self.header_icon = QLabel()
        self.header_icon.setFixedSize(64, 64)
        self.header_title = QLabel()
        self.header_title.setStyleSheet("font-size: 16pt; font-weight: bold")
        self.header_info = QLabel()
        self.header_info.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.header_info.setWordWrap(True)
        hdr = QHBoxLayout()
        hdr.addWidget(self.header_icon)
        hv = QVBoxLayout()
        hv.addWidget(self.header_title)
        hv.addWidget(self.header_info)
        hdr.addLayout(hv, 1)

        box = QGroupBox("Menu shortcut")
        form = QFormLayout(box)
        self.f_name = QLineEdit()
        self.f_comment = QLineEdit()
        self.f_categories = QLineEdit()
        self.f_categories.setPlaceholderText("e.g. Game;  Utility;  Development;  Graphics;")
        self.f_args = QLineEdit()
        self.f_args.setPlaceholderText("extra command-line options, e.g. --no-sandbox")
        self.f_wmclass = QLineEdit()
        self.f_wmclass.setPlaceholderText("only needed if the taskbar shows the wrong icon")
        self.f_terminal = QCheckBox("Run in a terminal")
        self.f_hidden = QCheckBox("Hide from the app menu")
        self.f_desktop = QCheckBox("Shortcut on the desktop")
        icon_row = QHBoxLayout()
        self.icon_preview = QLabel()
        self.icon_preview.setFixedSize(32, 32)
        b_icon = QPushButton(QIcon.fromTheme("document-open"), "Choose icon…")
        b_icon.clicked.connect(self.choose_icon)
        icon_row.addWidget(self.icon_preview)
        icon_row.addWidget(b_icon)
        icon_row.addStretch()
        form.addRow("Name", self.f_name)
        form.addRow("Description", self.f_comment)
        form.addRow("Categories", self.f_categories)
        form.addRow("Launch options", self.f_args)
        form.addRow("Window class", self.f_wmclass)
        form.addRow("Icon", icon_row)
        form.addRow("", self.f_terminal)
        form.addRow("", self.f_hidden)
        form.addRow("", self.f_desktop)
        save_row = QHBoxLayout()
        save_row.addStretch()
        self.b_revert = QPushButton("Revert")
        self.b_revert.clicked.connect(lambda: self.show_details(self.list.currentRow()))
        self.b_save = QPushButton(QIcon.fromTheme("document-save"), "Save shortcut")
        self.b_save.clicked.connect(self.save_shortcut)
        save_row.addWidget(self.b_revert)
        save_row.addWidget(self.b_save)
        form.addRow(save_row)
        note = QLabel("Your edits are kept when you update the app.")
        note.setStyleSheet("color: gray")
        form.addRow(note)

        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumBlockCount(2000)
        self.log.setPlaceholderText("Output from install, update and remove shows here.")

        right = QWidget()
        rv = QVBoxLayout(right)
        rv.addLayout(hdr)
        rv.addWidget(box)
        rv.addWidget(QLabel("Log"))
        rv.addWidget(self.log, 1)
        self.details = [box, self.header_icon]

        split = QSplitter()
        split.addWidget(self.list)
        split.addWidget(right)
        split.setSizes([320, 660])
        self.setCentralWidget(split)

        if not SCRIPT.exists():
            QMessageBox.critical(self, "Missing script", f"Can't find {SCRIPT}")
        if not self.askpass:
            self.write_log("warning: no graphical password prompt found (install ksshaskpass); root steps will fail.")
        self.refresh()

    # ---------- helpers ----------
    def current(self):
        row = self.list.currentRow()
        return self.apps[row] if 0 <= row < len(self.apps) else None

    def write_log(self, text):
        self.log.appendPlainText(text.rstrip("\n"))

    def run_script(self, args, then=None):
        if self.proc and self.proc.state() != QProcess.ProcessState.NotRunning:
            QMessageBox.information(self, "Busy", "Wait for the current job to finish.")
            return
        self.write_log(f"\n$ appimage-install.sh {shlex.join(args)}")
        p = QProcess(self)
        env = QProcessEnvironment.systemEnvironment()
        if self.askpass:
            env.insert("SUDO_ASKPASS", self.askpass)
        p.setProcessEnvironment(env)
        p.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        p.setStandardInputFile(QProcess.nullDevice())  # no terminal: script uses sudo -A, asks nothing
        p.readyReadStandardOutput.connect(lambda: self.write_log(bytes(p.readAllStandardOutput()).decode(errors="replace")))

        def done(code, _status):
            self.write_log("✔ done" if code == 0 else f"✘ failed (exit {code})")
            self.set_busy(False)
            keep = self.current().name if self.current() else None
            self.refresh(select=keep)
            if then:
                then(code)

        p.finished.connect(done)
        self.proc = p
        self.set_busy(True)
        p.start("bash", [str(SCRIPT), "--yes", *args])

    def set_busy(self, busy):
        self.setCursor(Qt.CursorShape.BusyCursor if busy else Qt.CursorShape.ArrowCursor)
        self.statusBar().showMessage("Working…" if busy else "")

    def pick_appimage(self, title):
        start = str(Path.home() / "Downloads")
        f, _ = QFileDialog.getOpenFileName(self, title, start, "AppImages (*.AppImage *.appimage);;All files (*)")
        return f

    # ---------- list ----------
    def refresh(self, select=None):
        if select is None and self.current():
            select = self.current().name
        self.list.blockSignals(True)
        self.list.clear()
        self.apps = installed_apps()
        row = 0
        for i, a in enumerate(self.apps):
            it = QListWidgetItem(QIcon(str(a.icon)) if a.icon else QIcon.fromTheme("application-x-executable"),
                                 f"{a.title}\n{a.installed}" + ("   · previous version kept" if a.old.exists() else ""))
            self.list.addItem(it)
            if a.name == select:
                row = i
        self.list.blockSignals(False)
        if self.apps:
            self.list.setCurrentRow(row)
            self.show_details(row)
        else:
            self.show_details(-1)

    def show_details(self, row):
        a = self.apps[row] if 0 <= row < len(self.apps) else None
        for w in (self.a_update, self.a_rollback, self.a_remove, self.a_launch, self.a_folder):
            w.setEnabled(a is not None)
        for w in self.details:
            w.setEnabled(a is not None)
        self.b_save.setEnabled(a is not None)
        self.b_revert.setEnabled(a is not None)
        if not a:
            self.header_title.setText("No AppImages installed" if not self.apps else "")
            self.header_info.setText("Click “Install AppImage…” or drop an .AppImage file on this window.")
            self.header_icon.clear()
            for f in (self.f_name, self.f_comment, self.f_categories, self.f_args, self.f_wmclass):
                f.clear()
            self.icon_preview.clear()
            return
        self.a_rollback.setEnabled(a.old.exists())
        a.desktop = DesktopFile(a.desktop_path)  # re-read
        d = a.desktop
        pm = QPixmap(str(a.icon)) if a.icon else QIcon.fromTheme("application-x-executable").pixmap(64)
        self.header_icon.setPixmap(pm.scaled(64, 64, Qt.AspectRatioMode.KeepAspectRatio,
                                             Qt.TransformationMode.SmoothTransformation))
        self.icon_preview.setPixmap(pm.scaled(32, 32, Qt.AspectRatioMode.KeepAspectRatio,
                                              Qt.TransformationMode.SmoothTransformation))
        self.header_title.setText(a.title)
        info = [f"Installed: {a.installed}   ({a.size_mb():.0f} MB)",
                f"File: {a.appimage}",
                f"Command: {a.name}"]
        if a.old.exists():
            info.append("Previous version kept (Roll back to use it)")
        if d.get("X-AppImage-Edited") == "true":
            info.append("Shortcut has your edits")
        self.header_info.setText("\n".join(info))
        self.f_name.setText(d.get("Name"))
        self.f_comment.setText(d.get("Comment"))
        self.f_categories.setText(d.get("Categories"))
        extra, self._field_code = split_exec(d.get("Exec"), a.appimage)
        self.f_args.setText(extra)
        self.f_wmclass.setText(d.get("StartupWMClass"))
        self.f_terminal.setChecked(d.get("Terminal").lower() == "true")
        self.f_hidden.setChecked(d.get("NoDisplay").lower() == "true")
        self.f_desktop.setChecked((DESKTOP_DIR / f"appimage-{a.name}.desktop").exists())

    # ---------- actions ----------
    def install_new(self):
        f = self.pick_appimage("Choose an AppImage to install")
        if f:
            self.install_file(f)

    def install_file(self, f, name=None):
        args = [f] + (["--name", name] if name else [])
        self.run_script(args, then=lambda code: self.offer_delete_download(f) if code == 0 else None)

    def offer_delete_download(self, f):
        p = Path(f)
        if p.exists() and str(p).startswith(str(Path.home() / "Downloads")):
            if QMessageBox.question(self, "Delete download?", f"Installed. Delete the downloaded file?\n\n{p}") \
                    == QMessageBox.StandardButton.Yes:
                p.unlink()
                self.write_log(f"Deleted {p}")

    def update_selected(self):
        a = self.current()
        if not a:
            return
        f = self.pick_appimage(f"Choose the new AppImage for {a.title}")
        if f:
            self.install_file(f, a.name)

    def rollback_selected(self):
        a = self.current()
        if a and QMessageBox.question(self, "Roll back", f"Swap {a.title} back to the previous version?") \
                == QMessageBox.StandardButton.Yes:
            self.run_script(["--rollback", a.name])

    def remove_selected(self):
        a = self.current()
        if not a:
            return
        if QMessageBox.warning(self, "Remove", f"Remove {a.title}?\n\nThis deletes {a.folder}, its menu shortcut "
                               f"and the '{a.name}' command.",
                               QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                               QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            (DESKTOP_DIR / f"appimage-{a.name}.desktop").unlink(missing_ok=True)
            self.run_script(["--remove", a.name])

    def launch_selected(self):
        a = self.current()
        if not a:
            return
        args = shlex.split(self.f_args.text()) if self.f_args.text() else []
        subprocess.Popen([str(a.appimage), *args], start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.statusBar().showMessage(f"Started {a.title}", 4000)

    def open_folder(self):
        a = self.current()
        if a:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(a.folder)))

    def choose_icon(self):
        a = self.current()
        if not a:
            return
        f, _ = QFileDialog.getOpenFileName(self, "Choose an icon", str(Path.home() / "Pictures"),
                                           "Images (*.png *.svg *.xpm *.jpg *.jpeg *.ico)")
        if f:
            self.run_script(["--set-icon", a.name, f], then=lambda c: self.sync_desktop_copy(a.name))

    def save_shortcut(self):
        a = self.current()
        if not a:
            return
        if not self.f_name.text().strip():
            QMessageBox.warning(self, "Name needed", "The shortcut needs a name.")
            return
        d = DesktopFile(a.desktop_path)
        d.set("Type", d.get("Type") or "Application")
        d.set("Name", self.f_name.text().strip())
        d.set("Comment", self.f_comment.text().strip())
        cats = self.f_categories.text().strip()
        d.set("Categories", cats if not cats or cats.endswith(";") else cats + ";")
        try:
            extra = shlex.split(self.f_args.text())
        except ValueError:
            QMessageBox.warning(self, "Launch options", "The launch options have an unclosed quote.")
            return
        d.set("Exec", " ".join([shlex.quote(str(a.appimage)) if " " in str(a.appimage) else f'"{a.appimage}"',
                                *[shlex.quote(x) for x in extra], getattr(self, "_field_code", "%U")]))
        d.set("TryExec", str(a.appimage))
        if a.icon:
            d.set("Icon", str(a.icon))
        d.set("StartupWMClass", self.f_wmclass.text().strip())
        d.set("Terminal", "true" if self.f_terminal.isChecked() else "false")
        d.set("NoDisplay", "true" if self.f_hidden.isChecked() else "")
        d.set("X-AppImage-Edited", "true")
        tmp = Path(tempfile.mkstemp(suffix=".desktop")[1])
        tmp.write_text(d.text())
        want_desktop = self.f_desktop.isChecked()

        def after(code):
            tmp.unlink(missing_ok=True)
            self.set_desktop_copy(a.name, want_desktop)

        self.run_script(["--set-desktop", a.name, str(tmp)], then=after)

    def set_desktop_copy(self, name, on):
        """Put a copy of the shortcut on the desktop, or take it away."""
        dst = DESKTOP_DIR / f"appimage-{name}.desktop"
        src = APPS / f"appimage-{name}.desktop"
        if on and src.exists():
            DESKTOP_DIR.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            dst.chmod(0o755)  # KDE/GNOME want desktop launchers executable
            if shutil.which("gio"):
                subprocess.run(["gio", "set", str(dst), "metadata::trusted", "true"], capture_output=True)
        elif not on:
            dst.unlink(missing_ok=True)
        self.show_details(self.list.currentRow())

    def sync_desktop_copy(self, name):
        if (DESKTOP_DIR / f"appimage-{name}.desktop").exists():
            self.set_desktop_copy(name, True)

    def add_self_to_menu(self):
        dst = Path.home() / ".local/share/applications/appimage-manager.desktop"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text("[Desktop Entry]\nType=Application\nName=AppImage Manager\n"
                       "Comment=Install, update and manage AppImages in /opt\n"
                       f"Exec=python3 {shlex.quote(str(Path(__file__).resolve()))} %F\n"
                       "Icon=system-software-install\nCategories=System;Utility;\n"
                       "MimeType=application/vnd.appimage;application/x-iso9660-appimage;\nTerminal=false\n")
        self.statusBar().showMessage(f"Added to the app menu ({dst})", 6000)

    # ---------- drag and drop ----------
    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls() and any(u.toLocalFile().lower().endswith(".appimage") for u in e.mimeData().urls()):
            e.acceptProposedAction()

    def dropEvent(self, e):
        files = [u.toLocalFile() for u in e.mimeData().urls() if u.toLocalFile().lower().endswith(".appimage")]
        if files:
            self.install_file(files[0])


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("AppImage Manager")
    # Only claim the app ID once its menu entry exists, or the desktop portal logs a warning
    if any((Path(d) / "applications/appimage-manager.desktop").exists()
           for d in [Path.home() / ".local/share", *os.environ.get("XDG_DATA_DIRS", "/usr/share").split(":")]):
        app.setDesktopFileName("appimage-manager")
    w = Main()
    w.show()
    # Opened with a file (e.g. "Open with AppImage Manager"): install it
    files = [a for a in sys.argv[1:] if a.lower().endswith(".appimage") and os.path.isfile(a)]
    if files:
        w.install_file(files[0])
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
