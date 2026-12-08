#!/usr/bin/env python3
"""Folder size alert: a desktop notification when a watched folder or disk is over its limit.

Folders have a size limit in GB; disks have a limit in percent full.

Usage:
  folder-size-alert.py              open the window: add or remove folders and disks, change limits and clean commands
  folder-size-alert.py tray         run in the system tray, checking at start and then every hour (run at login)
  folder-size-alert.py check        check once and notify if anything is over its limit
  folder-size-alert.py --install    run in the tray at every login, and add "Folder Size Alert" to the app menu
  folder-size-alert.py --uninstall  undo --install

In the tray the icon stays in the hidden part of the tray (the arrow) while everything is under its
limit, and shows itself when something goes over. Click it to open the window; middle-click to check now.

Clicking the notification opens the window with sizes filled in. Anything over its limit is
shown in red, with the command that cleans it: copy it, or run it in a terminal from the window.
Settings are kept in ~/.config/folder-size-alert.json.
"""
import json, os, shlex, shutil, subprocess, sys

CONFIG = os.path.expanduser("~/.config/folder-size-alert.json")
SELF = os.path.realpath(__file__)
UNIT = "folder-size-alert.service"
UNIT_FILE = os.path.expanduser(f"~/.config/systemd/user/{UNIT}")
DESKTOP_FILE = os.path.expanduser("~/.local/share/applications/folder-size-alert.desktop")
GB = 1024 ** 3
DISK_LIMIT = 90        # default: warn when a disk is more than 90% full
CHECK_MINUTES = 60     # default: how often the tray checks
ICONS = os.path.join(os.path.dirname(SELF), "icons")   # hdd-ok-*.svg, hdd-alert-*.svg (white: dark panel)
TRAY_NAME = "org.folder_size_alert.Tray"   # D-Bus name held while the tray runs, so only one runs


def folder_command(path):
    """Suggested command for a new folder: list its 20 largest items."""
    return f"du -sh {shlex.quote(path)}/* 2>/dev/null | sort -h | tail -20   # largest items"


def disk_command(mount):
    """Suggested command for a disk: its largest folders, staying on that disk."""
    return f"sudo du -xh -d2 {shlex.quote(mount)} 2>/dev/null | sort -h | tail -20   # largest folders on this disk"


def disks():
    """Mounted disks, one mount point per device (the shortest), without loop devices or EFI."""
    seen = {}
    with open("/proc/mounts") as f:
        for line in f:
            dev, mount, fstype = line.split()[:3]
            mount = mount.replace("\\040", " ")
            if not dev.startswith("/dev/") or dev.startswith("/dev/loop") or mount.startswith("/boot"):
                continue
            if dev not in seen or len(mount) < len(seen[dev]):
                seen[dev] = mount
    return sorted(seen.values())


def defaults():
    return {"check_every_minutes": CHECK_MINUTES,
            "folders": [{"path": "/var/cache/pacman/pkg", "limit_gb": 20,
                         "command": "sudo paccache -r   # keep the 3 newest versions of each package"}],
            "disks": [{"mount": m, "limit_percent": DISK_LIMIT, "command": disk_command(m)} for m in disks()]}


def load():
    try:
        with open(CONFIG) as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        return defaults()
    cfg.setdefault("folders", [])
    cfg.setdefault("check_every_minutes", CHECK_MINUTES)
    if "disks" not in cfg:   # settings saved before disks were added
        cfg["disks"] = defaults()["disks"]
    return cfg


def save(cfg):
    os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
    tmp = CONFIG + ".tmp"
    with open(tmp, "w") as f:
        json.dump(cfg, f, indent=2)
    os.replace(tmp, CONFIG)


def size_of(path):
    """Folder size in bytes, or None if the folder can't be read. Unreadable subfolders are skipped."""
    if not os.path.isdir(path):
        return None
    r = subprocess.run(["du", "-sb", path], capture_output=True, text=True)
    try:
        return int(r.stdout.split()[0])
    except (IndexError, ValueError):
        return None


def disk_use(mount):
    """(used bytes, total bytes, percent full as df shows it), or None if it isn't mounted."""
    try:
        u = shutil.disk_usage(mount)
    except OSError:
        return None
    return u.used, u.total, 100 * u.used / ((u.used + u.free) or 1)


def fmt(b):
    if b is None:
        return "?"
    if b >= 1024 * GB:
        return f"{b / 1024 / GB:.2f} TB"
    return f"{b / GB:.1f} GB" if b >= GB else f"{b / 1024 ** 2:.0f} MB"


def fmt_disk(d):
    return "?" if d is None else f"{d[2]:.0f}% full ({fmt(d[0])} of {fmt(d[1])})"


# ---------- checking ----------

def scan(verbose=True):
    """Measure everything. Returns {path: description} for whatever is over its limit."""
    cfg, over = load(), {}
    for f in cfg["folders"]:
        b = size_of(f["path"])
        state = "unreadable" if b is None else ("OVER" if b > f["limit_gb"] * GB else "ok")
        if verbose:
            print(f"{state:10} folder {fmt(b):>9} / {f['limit_gb']} GB  {f['path']}", flush=True)
        if state == "OVER":
            over[f["path"]] = f"{f['path']}: {fmt(b)} (limit {f['limit_gb']} GB)"
    for d in cfg["disks"]:
        u = disk_use(d["mount"])
        state = "unreadable" if u is None else ("OVER" if u[2] > d["limit_percent"] else "ok")
        if verbose:
            print(f"{state:10} disk   {fmt_disk(u)} / limit {d['limit_percent']}%  {d['mount']}", flush=True)
        if state == "OVER":
            over[d["mount"]] = (f"Disk {d['mount']}: {u[2]:.0f}% full, {fmt(u[1] - u[0])} free "
                                f"(limit {d['limit_percent']}%)")
    return over


def notify(over):
    """Show the notification and wait for it. True if it was clicked."""
    title = ("Disk space: 1 item needs cleaning" if len(over) == 1
             else f"Disk space: {len(over)} items need cleaning")
    body = "\n".join(over.values()) + "\nClick to see what to run."
    try:
        r = subprocess.run(["notify-send", "--app-name=Folder Size Alert", "--icon=drive-harddisk",
                            "--action=default=Show", "--action=show=Show details", title, body],
                           capture_output=True, text=True)
    except FileNotFoundError:
        print("notify-send isn't installed", file=sys.stderr)
        return False
    return r.stdout.strip() in ("default", "show")


def check():
    over = scan()
    if over and notify(over):
        subprocess.Popen([sys.executable, SELF, "--report"], start_new_session=True)


# ---------- install ----------

def install():
    os.makedirs(os.path.dirname(UNIT_FILE), exist_ok=True)
    with open(UNIT_FILE, "w") as f:
        f.write(f"""[Unit]
Description=Folder size alert: tray icon that warns when a watched folder or disk is over its limit
After=graphical-session.target
PartOf=graphical-session.target

[Service]
Type=simple
# Give the desktop's tray and notification service a moment to start
ExecStartPre=/usr/bin/sleep 15
ExecStart={sys.executable} {SELF} tray
Restart=on-failure
RestartSec=30

[Install]
WantedBy=graphical-session.target
""")
    os.makedirs(os.path.dirname(DESKTOP_FILE), exist_ok=True)
    with open(DESKTOP_FILE, "w") as f:
        f.write(f"""[Desktop Entry]
Type=Application
Name=Folder Size Alert
Comment=Choose folders and disks to watch, and their limits
Exec={sys.executable} {SELF}
Icon=drive-harddisk
Categories=System;Utility;
""")
    save(load())
    subprocess.run(["systemctl", "--user", "daemon-reload"], check=True)
    subprocess.run(["systemctl", "--user", "enable", UNIT], check=True)
    subprocess.run(["systemctl", "--user", "restart", UNIT], check=True)
    print(f"Installed: running in the tray now and at every login. Settings: {CONFIG}")
    print('"Folder Size Alert" is in the app menu.')


def uninstall():
    subprocess.run(["systemctl", "--user", "disable", "--now", UNIT], stderr=subprocess.DEVNULL)
    for p in (UNIT_FILE, DESKTOP_FILE):
        if os.path.exists(p):
            os.remove(p)
    subprocess.run(["systemctl", "--user", "daemon-reload"])
    print(f"Removed the tray service and the menu entry. Settings are kept in {CONFIG}")


# ---------- window and tray ----------

def gui(mode):
    from PyQt6.QtCore import (QObject, Qt, QThread, QTimer, pyqtClassInfo, pyqtProperty, pyqtSignal,
                              pyqtSlot)
    from PyQt6.QtDBus import (QDBusAbstractAdaptor, QDBusConnection, QDBusConnectionInterface,
                              QDBusInterface, QDBusServiceWatcher)
    from PyQt6.QtGui import QColor, QGuiApplication
    from PyQt6.QtWidgets import (QApplication, QDoubleSpinBox, QFileDialog, QHBoxLayout, QHeaderView,
                                 QInputDialog, QLabel, QMessageBox, QPushButton, QSpinBox, QTableWidget,
                                 QTableWidgetItem, QVBoxLayout, QWidget)

    WHAT, KIND, USAGE, LIMIT, CMD = range(5)
    RED = QColor("#d32f2f")

    class Measurer(QThread):
        done = pyqtSignal(str, str, object)   # kind, path, result

        def __init__(self, items):
            super().__init__()
            self.items = items

        def run(self):
            for kind, path in self.items:
                self.done.emit(kind, path, disk_use(path) if kind == "disk" else size_of(path))

    class Win(QWidget):
        def __init__(self, tray=None):
            super().__init__()
            self.tray = tray
            self.setWindowTitle("Folder Size Alert")
            self.resize(1080, 440)
            self.results = {}   # (kind, path) -> size in bytes, or disk_use() tuple
            self.loading = True
            self.workers = []

            self.info = QLabel()
            self.info.setWordWrap(True)
            self.table = QTableWidget(0, 5)
            self.table.setHorizontalHeaderLabels(["Folder or disk", "Type", "Usage", "Warn above",
                                                  "Clean command (editable)"])
            h = self.table.horizontalHeader()
            for c in (WHAT, KIND, USAGE, LIMIT):
                h.setSectionResizeMode(c, QHeaderView.ResizeMode.ResizeToContents)
            h.setSectionResizeMode(CMD, QHeaderView.ResizeMode.Stretch)
            self.table.verticalHeader().setVisible(False)
            self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
            self.table.itemChanged.connect(self.changed)

            def button(text, slot, tip):
                b = QPushButton(text)
                b.clicked.connect(slot)
                b.setToolTip(tip)
                return b

            top = QHBoxLayout()
            for b in (button("Add folder…", self.add_folder, "Watch a folder's size"),
                      button("Add disk…", self.add_disk, "Watch how full a disk is"),
                      button("Remove", self.remove, "Stop watching the selected row"),
                      button("Check now", self.measure, "Measure everything again")):
                top.addWidget(b)
            top.addStretch()
            row = QHBoxLayout()
            row.addWidget(QLabel("Selected row:"))
            for b in (button("Copy command", self.copy, "Copy the clean command to the clipboard"),
                      button("Run in terminal", self.run_cmd, "Open Konsole and run the clean command"),
                      button("Open folder", self.open_folder, "Show it in the file manager")):
                row.addWidget(b)
            row.addStretch()
            self.every = QSpinBox()
            self.every.setRange(5, 24 * 60)
            self.every.setSingleStep(15)
            self.every.setSuffix(" minutes")
            row.addWidget(QLabel("Tray checks every"))
            row.addWidget(self.every)

            lay = QVBoxLayout(self)
            lay.addWidget(self.info)
            lay.addLayout(top)
            lay.addWidget(self.table)
            lay.addLayout(row)
            lay.addWidget(QLabel("Folders warn above a size in GB; disks warn above a percentage full. "
                                 "Changes are saved as you make them."))

            self.cfg = load()
            self.every.setValue(int(self.cfg["check_every_minutes"]))
            self.every.valueChanged.connect(self.changed)
            for f in self.cfg["folders"]:
                self.add_row("folder", f["path"], f["limit_gb"], f.get("command", ""))
            for d in self.cfg["disks"]:
                self.add_row("disk", d["mount"], d["limit_percent"], d.get("command", ""))
            self.loading = False
            save(self.cfg)   # writes the default disks if the settings didn't have any
            self.update_info()
            self.measure()

        # rows
        def add_row(self, kind, path, limit, command):
            was, self.loading = self.loading, True
            r = self.table.rowCount()
            self.table.insertRow(r)
            for c, text in ((WHAT, path), (KIND, "Disk" if kind == "disk" else "Folder"), (USAGE, "–")):
                item = QTableWidgetItem(text)
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                if c == WHAT:
                    item.setData(Qt.ItemDataRole.UserRole, kind)
                self.table.setItem(r, c, item)
            spin = QDoubleSpinBox()
            if kind == "disk":
                spin.setRange(1, 100)
                spin.setDecimals(0)
                spin.setSuffix(" % full")
            else:
                spin.setRange(0.01, 100000)
                spin.setDecimals(2)
                spin.setSuffix(" GB")
            spin.setValue(float(limit))
            spin.valueChanged.connect(self.changed)
            self.table.setCellWidget(r, LIMIT, spin)
            self.table.setItem(r, CMD, QTableWidgetItem(command))
            self.loading = was
            self.paint(r)
            return r

        def key(self, r):
            it = self.table.item(r, WHAT)
            return it.data(Qt.ItemDataRole.UserRole), it.text()

        def limit(self, r):
            return self.table.cellWidget(r, LIMIT).value()

        def selected(self):
            rows = self.table.selectionModel().selectedRows()
            if rows:
                return rows[0].row()
            QMessageBox.information(self, "Folder Size Alert", "Select a row first.")
            return None

        # saving
        def changed(self, *_):
            if self.loading:
                return
            folders, dsks = [], []
            for r in range(self.table.rowCount()):
                kind, path = self.key(r)
                cmd = self.table.item(r, CMD).text()
                if kind == "disk":
                    dsks.append({"mount": path, "limit_percent": round(self.limit(r)), "command": cmd})
                else:
                    folders.append({"path": path, "limit_gb": round(self.limit(r), 2), "command": cmd})
            self.cfg["folders"], self.cfg["disks"] = folders, dsks
            self.cfg["check_every_minutes"] = self.every.value()
            save(self.cfg)
            for r in range(self.table.rowCount()):
                self.paint(r)
            self.update_info()
            if self.tray:
                self.tray.settings_changed()

        # measuring
        def measure(self, keys=None):
            keys = keys or [self.key(r) for r in range(self.table.rowCount())]
            self.loading = True
            for r in range(self.table.rowCount()):
                if self.key(r) in keys:
                    self.table.item(r, USAGE).setText("measuring…")
            self.loading = False
            w = Measurer(keys)
            w.done.connect(self.got)
            w.finished.connect(lambda: self.workers.remove(w))
            self.workers.append(w)
            w.start()

        def got(self, kind, path, result):
            self.results[(kind, path)] = result
            self.loading = True
            for r in range(self.table.rowCount()):
                if self.key(r) == (kind, path):
                    if result is None:
                        text = "can't read" if kind == "folder" else "not mounted"
                    else:
                        text = fmt_disk(result) if kind == "disk" else fmt(result)
                    self.table.item(r, USAGE).setText(text)
                    self.paint(r)
            self.loading = False
            self.update_info()

        def over(self, r):
            kind, path = self.key(r)
            res = self.results.get((kind, path))
            if res is None:
                return False
            return res[2] > self.limit(r) if kind == "disk" else res > self.limit(r) * GB

        def paint(self, r):
            was, self.loading = self.loading, True   # color changes aren't user edits
            red = self.over(r)
            for c in (WHAT, KIND, USAGE, CMD):
                it = self.table.item(r, c)
                if it is not None:
                    it.setForeground(RED if red else self.palette().text().color())
                    f = it.font()
                    f.setBold(red)
                    it.setFont(f)
            self.loading = was

        def update_info(self):
            bad = [self.key(r)[1] for r in range(self.table.rowCount()) if self.over(r)]
            if bad:
                self.info.setText(f"<b style='color:#d32f2f'>Over the limit: {', '.join(bad)}</b><br>"
                                  "Select a red row, then copy its command or run it in a terminal.")
            elif self.results:
                self.info.setText("Everything is under its limit.")
            else:
                self.info.setText("Watched folders and disks.")

        # buttons
        def watched(self, key):
            if any(self.key(r) == key for r in range(self.table.rowCount())):
                QMessageBox.information(self, "Folder Size Alert", f"{key[1]} is already watched.")
                return True
            return False

        def add_folder(self):
            path = QFileDialog.getExistingDirectory(self, "Folder to watch", os.path.expanduser("~"))
            if not path or self.watched(("folder", path)):
                return
            self.after_add(self.add_row("folder", path, 20, folder_command(path)))

        def add_disk(self):
            choices = [m for m in disks()
                       if not any(self.key(r) == ("disk", m) for r in range(self.table.rowCount()))]
            if not choices:
                QMessageBox.information(self, "Folder Size Alert", "Every mounted disk is already watched.")
                return
            labels = [f"{m}   ({fmt_disk(disk_use(m))})" for m in choices]
            label, ok = QInputDialog.getItem(self, "Add disk", "Disk to watch:", labels, 0, False)
            if ok:
                mount = choices[labels.index(label)]
                self.after_add(self.add_row("disk", mount, DISK_LIMIT, disk_command(mount)))

        def after_add(self, r):
            self.changed()
            self.table.selectRow(r)
            self.measure([self.key(r)])

        def remove(self):
            r = self.selected()
            if r is None:
                return
            if QMessageBox.question(self, "Folder Size Alert",
                                    f"Stop watching {self.key(r)[1]}?\n(Nothing on disk is touched.)"
                                    ) == QMessageBox.StandardButton.Yes:
                self.table.removeRow(r)
                self.changed()

        def command(self, r):
            return self.table.item(r, CMD).text().strip()

        def copy(self):
            r = self.selected()
            if r is not None:
                QGuiApplication.clipboard().setText(self.command(r))
                self.info.setText(f"Copied: <code>{self.command(r)}</code>")

        def run_cmd(self):
            r = self.selected()
            if r is None or not self.command(r):
                return
            cmd = self.command(r)
            if QMessageBox.question(self, "Run in terminal",
                                    f"Open a terminal and run:\n\n{cmd}") != QMessageBox.StandardButton.Yes:
                return
            path = self.key(r)[1]
            subprocess.Popen(["konsole", "--hold", "--workdir",
                              path if os.path.isdir(path) else os.path.expanduser("~"), "-e", "bash", "-c",
                              f"echo '$ '{shlex.quote(cmd)}; {cmd}; echo; echo 'Done. Close this window when finished.'"],
                             start_new_session=True)

        def open_folder(self):
            r = self.selected()
            if r is not None:
                subprocess.Popen(["xdg-open", self.key(r)[1]], start_new_session=True)

    # --- tray: a KDE/freedesktop StatusNotifierItem, so it can ask to be hidden ("Passive") ---

    @pyqtClassInfo("D-Bus Interface", "org.kde.StatusNotifierItem")
    class Sni(QDBusAbstractAdaptor):
        NewStatus = pyqtSignal(str)
        NewTitle = pyqtSignal()
        NewIcon = pyqtSignal()

        def __init__(self, parent, tray):
            super().__init__(parent)
            self.tray = tray

        @pyqtProperty(str)
        def Category(self):
            return "SystemServices"

        @pyqtProperty(str)
        def Id(self):
            return "folder-size-alert"

        @pyqtProperty(str)
        def Title(self):
            return self.tray.title

        @pyqtProperty(str)
        def Status(self):
            return self.tray.status

        @pyqtProperty(str)
        def IconThemePath(self):
            return ICONS

        @pyqtProperty(str)
        def IconName(self):
            return self.tray.icon("ok" if self.tray.status == "Passive" else "alert")

        @pyqtProperty(str)
        def AttentionIconName(self):
            return self.tray.icon("alert")

        @pyqtProperty(bool)
        def ItemIsMenu(self):
            return False

        @pyqtProperty(int)
        def WindowId(self):
            return 0

        @pyqtSlot(int, int)
        def Activate(self, x, y):
            self.tray.open_window()

        @pyqtSlot(int, int)
        def ContextMenu(self, x, y):
            self.tray.open_window()

        @pyqtSlot(int, int)
        def SecondaryActivate(self, x, y):
            self.tray.check_now()

        @pyqtSlot(int, str)
        def Scroll(self, delta, orientation):
            pass

    class Scanner(QThread):
        done = pyqtSignal(object)

        def run(self):
            self.done.emit(scan(verbose=True))

    class Notifier(QThread):
        clicked = pyqtSignal()

        def __init__(self, over):
            super().__init__()
            self.over = over

        def run(self):
            if notify(self.over):
                self.clicked.emit()

    class Tray(QObject):
        def __init__(self):
            super().__init__()
            self.status, self.title = "Passive", "Folder Size Alert: checking…"
            self.notified = set()     # paths already notified; notify again only once they drop back under
            self.win = None
            self.threads = []
            self.bus = QDBusConnection.sessionBus()
            self.sni = Sni(self, self)
            self.bus.registerObject("/StatusNotifierItem", self)
            self.service = f"org.kde.StatusNotifierItem-{os.getpid()}-1"
            self.bus.registerService(self.service)
            self.register()
            # Register again if the tray host restarts (e.g. plasmashell restarts)
            self.watcher = QDBusServiceWatcher("org.kde.StatusNotifierWatcher", self.bus,
                                               QDBusServiceWatcher.WatchModeFlag.WatchForRegistration, self)
            self.watcher.serviceRegistered.connect(lambda _: self.register())
            QGuiApplication.instance().paletteChanged.connect(lambda _: self.sni.NewIcon.emit())
            self.timer = QTimer(self)
            self.timer.timeout.connect(self.check_now)
            self.settings_changed()
            QTimer.singleShot(2000, self.check_now)

        def icon(self, state):
            """hdd-ok-white / hdd-alert-black etc.: white on a dark color scheme, black on a light one."""
            dark = QGuiApplication.palette().window().color().lightness() < 128
            name = f"hdd-{state}-{'white' if dark else 'black'}"
            return name if os.path.exists(os.path.join(ICONS, name + ".svg")) else \
                ("drive-harddisk" if state == "ok" else "dialog-warning")   # theme icons if the files are missing

        def register(self):
            QDBusInterface("org.kde.StatusNotifierWatcher", "/StatusNotifierWatcher",
                           "org.kde.StatusNotifierWatcher", self.bus).call("RegisterStatusNotifierItem", self.service)

        def settings_changed(self):
            self.timer.start(int(load()["check_every_minutes"]) * 60 * 1000)

        def check_now(self):
            t = Scanner()
            t.done.connect(self.scanned)
            self.start(t)

        def start(self, t):
            t.finished.connect(lambda: self.threads.remove(t))
            self.threads.append(t)
            t.start()

        def scanned(self, over):
            self.status = "NeedsAttention" if over else "Passive"
            self.title = ("Folder Size Alert: " + "; ".join(over.values())) if over else \
                         "Folder Size Alert: everything is under its limit"
            self.sni.NewStatus.emit(self.status)
            self.sni.NewTitle.emit()
            self.sni.NewIcon.emit()
            new = {p: d for p, d in over.items() if p not in self.notified}
            self.notified = set(over)
            if new:
                n = Notifier(over)
                n.clicked.connect(self.open_window)
                self.start(n)

        def open_window(self):
            if self.win is None or not self.win.isVisible():
                self.win = Win(self)
                self.win.destroyed.connect(lambda: setattr(self, "win", None))
                self.win.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            else:
                self.win.measure()
            self.win.show()
            self.win.raise_()
            self.win.activateWindow()

    app = QApplication.instance() or QApplication(sys.argv)
    app.setDesktopFileName("folder-size-alert")
    if mode == "tray":
        bus = QDBusConnection.sessionBus()
        if not bus.isConnected():
            sys.exit("No D-Bus session; the tray needs a desktop session.")
        if not bus.registerService(TRAY_NAME):
            sys.exit("The tray is already running.")
        app.setQuitOnLastWindowClosed(False)
        app.tray = Tray()
    else:
        app.win = Win()
        app.win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "check":
        check()
    elif arg == "--install":
        install()
    elif arg == "--uninstall":
        uninstall()
    elif arg == "tray":
        gui("tray")
    elif arg in ("", "--report"):  # --report: opened from a notification of "check"
        gui("window")
    else:
        print(__doc__)
        sys.exit(1)
