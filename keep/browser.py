"""Open the site in a browser that is already running (Windows)."""
import os, subprocess, webbrowser

# Checked in this order. Edge is last resort through the system default.
BROWSERS = ["chrome", "brave", "firefox", "opera", "vivaldi"]

# Stops black windows flashing when there is no console.
HIDDEN = getattr(subprocess, "CREATE_NO_WINDOW", 0)

def open_site(url):
    if os.name == "nt":
        running = subprocess.run(["tasklist"], capture_output=True, text=True, errors="ignore", creationflags=HIDDEN).stdout.lower()
        for name in BROWSERS:
            if f"{name}.exe" in running:
                subprocess.run(f'start "" {name} "{url}"', shell=True, creationflags=HIDDEN)
                return
    webbrowser.open(url)
