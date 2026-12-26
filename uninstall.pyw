"""Graphical uninstaller for The Daily Keep. Double-click to run."""
import json, os, shutil, subprocess, urllib.request
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

HERE = Path(__file__).resolve().parent
WINDOWS = os.name == "nt"
DEFAULT_APP = (Path(os.environ["LOCALAPPDATA"]) / "Programs" / "TheDailyKeep" if WINDOWS
               else Path.home() / ".local" / "share" / "the-daily-keep")

def settings(folder):
    try:
        return json.loads((folder / "settings.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}

def locations():
    # An installed copy has settings.json; the unzipped download does not.
    app = HERE if settings(HERE) else Path(settings(DEFAULT_APP).get("app_dir", DEFAULT_APP))
    data = Path(settings(app).get("data_dir", Path.home() / "KeepData"))
    return app, data

def remove_shortcuts():
    if WINDOWS:
        script = """foreach ($f in [Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('Programs')) {
          Remove-Item "$f\\The Daily Keep.lnk" -ErrorAction SilentlyContinue }"""
        subprocess.run(["powershell", "-NoProfile", "-Command", script], creationflags=subprocess.CREATE_NO_WINDOW)
    else:
        for folder in (Path.home() / "Desktop", Path.home() / ".local/share/applications"):
            (folder / "the-daily-keep.desktop").unlink(missing_ok=True)

def remove_if_empty(folder):
    try:
        folder.rmdir()
    except OSError:
        pass  # missing, or holds files that are not ours

def uninstall(app, data, delete_data):
    try:
        request = urllib.request.Request("http://127.0.0.1:8765/api/quit", data=b"{}", headers={"X-Keep": "1"})
        urllib.request.urlopen(request, timeout=2)
    except OSError:
        pass  # not running
    remove_shortcuts()
    # Only our own files are removed, never a whole chosen folder.
    for part in ("keep", "static", "__pycache__"):
        shutil.rmtree(app / part, ignore_errors=True)
    for folder in {app, DEFAULT_APP}:
        for name in ("run.py", "settings.json", "uninstall.pyw"):
            (folder / name).unlink(missing_ok=True)
        remove_if_empty(folder)
    if delete_data:
        for folder in {data, Path.home() / "KeepData"}:
            for file in [folder / "keep-data.json", folder / "keep-data.tmp", folder / "error.log",
                         *folder.glob("backups/keep-*.json")]:
                file.unlink(missing_ok=True)
            remove_if_empty(folder / "backups")
            remove_if_empty(folder)

def main():
    if WINDOWS:
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass
    root = tk.Tk()
    root.title("Uninstall The Daily Keep")
    app, data = locations()
    wrap = int(500 * max(1.0, root.winfo_fpixels("1i") / 96))
    box = ttk.Frame(root, padding=20)
    box.pack()
    ttk.Label(box, wraplength=wrap, text=f"This removes the app and its shortcuts.\n\nApp: {app}\n\nYour data is kept in: {data}").pack(anchor="w")
    delete = tk.BooleanVar(value=False)
    ttk.Checkbutton(box, text="Also delete my data and backups (cannot be undone)", variable=delete).pack(anchor="w", pady=14)

    def run():
        if delete.get() and not messagebox.askyesno("Delete data", "Permanently delete all your saved entries and backups?", default="no"):
            return
        try:
            uninstall(app, data, delete.get())
        except Exception as error:
            return messagebox.showerror("Uninstall failed", str(error))
        messagebox.showinfo("Done", "The Daily Keep was removed." + ("" if delete.get() else f"\nYour data is still in {data}"))
        root.destroy()

    ttk.Button(box, text="Uninstall", command=run).pack(side="right")
    ttk.Button(box, text="Cancel", command=root.destroy).pack(side="right", padx=8)
    root.mainloop()

if __name__ == "__main__":
    main()
