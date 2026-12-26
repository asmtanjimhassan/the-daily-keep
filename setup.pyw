"""Graphical installer for The Daily Keep. Double-click to run."""
import json, os, shutil, subprocess, sys, urllib.request
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

SOURCE = Path(__file__).resolve().parent
WINDOWS = os.name == "nt"
APP_DIR = (Path(os.environ["LOCALAPPDATA"]) / "Programs" / "TheDailyKeep" if WINDOWS
           else Path.home() / ".local" / "share" / "the-daily-keep")
NAME = "The Daily Keep"
PYTHON = str(Path(sys.executable).with_name("pythonw.exe")) if WINDOWS else sys.executable

def previous_data_dir(app_dir):
    try:
        return json.loads((app_dir / "settings.json").read_text(encoding="utf-8"))["data_dir"]
    except (OSError, ValueError, KeyError):
        return str(Path.home() / "KeepData")

def stop_running_app():
    try:
        request = urllib.request.Request("http://127.0.0.1:8765/api/quit", data=b"{}", headers={"X-Keep": "1"})
        urllib.request.urlopen(request, timeout=2)
    except OSError:
        pass  # not running

def shortcuts(app_dir, desktop, menu):
    if WINDOWS:
        script = """$s = New-Object -ComObject WScript.Shell
        $folders = @(); if ($env:K_DESKTOP) { $folders += [Environment]::GetFolderPath('Desktop') }
        if ($env:K_MENU) { $folders += [Environment]::GetFolderPath('Programs') }
        foreach ($f in $folders) { $l = $s.CreateShortcut("$f\\The Daily Keep.lnk"); $l.TargetPath = $env:K_PYTHON
          $l.Arguments = '"' + $env:K_APP + '\\run.py"'; $l.WorkingDirectory = $env:K_APP
          $l.IconLocation = $env:K_APP + '\\static\\logo.ico'; $l.Save() }"""
        env = dict(os.environ, K_PYTHON=PYTHON, K_APP=str(app_dir),
                   K_DESKTOP="1" if desktop else "", K_MENU="1" if menu else "")
        subprocess.run(["powershell", "-NoProfile", "-Command", script], env=env, check=True,
                       creationflags=subprocess.CREATE_NO_WINDOW)
        return
    entry = (f"[Desktop Entry]\nType=Application\nName={NAME}\nExec=\"{PYTHON}\" \"{app_dir / 'run.py'}\"\n"
             f"Icon={app_dir / 'static' / 'logo.png'}\nTerminal=false\n")
    folders = ([Path.home() / "Desktop"] if desktop else []) + ([Path.home() / ".local/share/applications"] if menu else [])
    for folder in folders:
        folder.mkdir(parents=True, exist_ok=True)
        file = folder / "the-daily-keep.desktop"
        file.write_text(entry, encoding="utf-8")
        file.chmod(0o755)

def install(app_dir, data_dir, desktop, menu):
    stop_running_app()
    old_data = Path(previous_data_dir(APP_DIR)) / "keep-data.json"
    data_dir.mkdir(parents=True, exist_ok=True)
    new_data = data_dir / "keep-data.json"
    if old_data.exists() and not new_data.exists():
        shutil.copy2(old_data, new_data)  # the original stays where it was
    ignore = shutil.ignore_patterns("__pycache__")
    for part in ("keep", "static"):
        shutil.copytree(SOURCE / part, app_dir / part, dirs_exist_ok=True, ignore=ignore)
    shutil.copy2(SOURCE / "run.py", app_dir / "run.py")
    shutil.copy2(SOURCE / "uninstall.pyw", app_dir / "uninstall.pyw")
    settings = json.dumps({"data_dir": str(data_dir), "app_dir": str(app_dir)})
    (app_dir / "settings.json").write_text(settings, encoding="utf-8")
    if app_dir != APP_DIR:  # remember the choice for the next update
        APP_DIR.mkdir(parents=True, exist_ok=True)
        (APP_DIR / "settings.json").write_text(settings, encoding="utf-8")
    shortcuts(app_dir, desktop, menu)

def main():
    if WINDOWS:  # draw at the screen's real resolution instead of being stretched
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass
    root = tk.Tk()
    scale = max(1.0, root.winfo_fpixels("1i") / 96)  # 1.5 at 150% scaling
    root.title(f"{NAME} Setup")
    root.geometry(f"{int(600 * scale)}x{int(500 * scale)}")
    logo = tk.PhotoImage(file=str(SOURCE / "static" / "logo.png")).subsample(3)
    root.iconphoto(True, logo)
    header = ttk.Frame(root, padding=16)
    header.pack(fill="x")
    ttk.Label(header, image=logo).pack(side="left")
    ttk.Label(header, text=NAME, font=("Georgia", 22, "bold")).pack(side="left", padx=14)
    body = ttk.Frame(root, padding=(20, 0))
    body.pack(fill="both", expand=True)
    buttons = ttk.Frame(root, padding=16)
    buttons.pack(fill="x", side="bottom", before=body)

    app_dir = tk.StringVar(value=str(APP_DIR))
    data_dir = tk.StringVar(value=previous_data_dir(APP_DIR))
    desktop, menu, launch = (tk.BooleanVar(value=True) for _ in range(3))

    def page(text, *actions):
        for widget in body.winfo_children() + buttons.winfo_children():
            widget.destroy()
        ttk.Label(body, text=text, wraplength=int(550 * scale), justify="left").pack(anchor="w", pady=8)
        for label, command in reversed(actions):
            ttk.Button(buttons, text=label, command=command).pack(side="right", padx=4)

    def folder_row(label, variable):
        ttk.Label(body, text=label).pack(anchor="w", pady=(8, 2))
        row = ttk.Frame(body)
        row.pack(fill="x")
        ttk.Entry(row, textvariable=variable).pack(side="left", fill="x", expand=True)
        def browse():
            chosen = filedialog.askdirectory()
            if chosen:
                variable.set(str(Path(chosen) / ("TheDailyKeep" if variable is app_dir else "KeepData")))
        ttk.Button(row, text="Browse…", command=browse).pack(side="left", padx=(6, 0))

    def welcome():
        page("Welcome. This installs The Daily Keep, your offline place for bookmarks, professors, programs and deadlines.\n\n"
             "It opens in your web browser and runs only on this computer. Nothing is synced or uploaded.\n\n"
             "Your data is one file, keep-data.json, in a folder you choose next. Backups go in a 'backups' folder beside it. "
             "The file is not encrypted, so do not store passwords in it.",
             ("Cancel", root.destroy), ("Next", options))

    def options():
        page("Choose where things go.", ("Back", welcome), ("Install", run))
        folder_row("Install the app in:", app_dir)
        folder_row("Keep your data in:", data_dir)
        for text, variable in (("Create a desktop icon", desktop),
                               ("Add to the Start menu" if WINDOWS else "Add to the applications menu", menu),
                               ("Launch The Daily Keep after installation", launch)):
            ttk.Checkbutton(body, text=text, variable=variable).pack(anchor="w", pady=(10, 0))

    def run():
        try:
            target = Path(app_dir.get()).expanduser().resolve()
            data = Path(data_dir.get()).expanduser().resolve()
            install(target, data, desktop.get(), menu.get())
        except Exception as error:
            return messagebox.showerror("Installation failed", str(error))
        def finish():
            if launch.get():
                subprocess.Popen([PYTHON, str(target / "run.py")], cwd=target)
            root.destroy()
        page(f"Installation complete.\n\nApp: {target}\n\nData: {data / 'keep-data.json'}", ("Finish", finish))

    welcome()
    root.mainloop()

if __name__ == "__main__":
    main()
