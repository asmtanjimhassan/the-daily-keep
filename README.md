<p align="left">
  <img src="static/logo.png" width="140" alt="The Daily Keep logo"/>
</p>

# The Daily Keep

An offline bookmark manager and graduate application tracker with a newspaper-style interface.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-lightgrey)
![Dependencies](https://img.shields.io/badge/pip%20packages-none-brightgreen)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![GitHub release](https://img.shields.io/github/v/release/asmtanjimhassan/the-daily-keep)](https://github.com/asmtanjimhassan/the-daily-keep/releases)

## Overview

The Daily Keep stores your links, professors, programs and universities in one place. It runs a small web server on your own computer and opens in your browser. There is no account, no sync and no cloud.

## Features

- **Bookmarks with tags**, with clickable suggestions from tags you already use
- **Professors table**: email, research interests, paper read, fit rating, contact status and follow-up date
- **Programs table**: degree, deadline, fee, funding, English requirement, status and document checklist
- **Universities page** grouping programs, professors and links
- **Coming up** column for deadlines and follow-ups, with overdue items in red
- **Sorting, filtering and CSV export** for the professor and program tables
- **Search**, an Important page and 20 entries per page
- **Save to Keep** bookmarks bar button for one-click saving
- **Automatic backups**, plus manual export and import

## System Requirements

| Requirement | Details |
|---|---|
| Operating system | Windows or Linux |
| Python | 3.8 or higher |
| Tkinter | Needed for the setup and uninstall windows |
| Browser | A current version of Chrome, Edge, Brave or Firefox |

No `pip install` is needed. The app uses only the Python standard library.

## Installation

### Windows

1. Install [Python](https://www.python.org/) and keep the **Tcl/Tk** option ticked.
2. [Download The Daily Keep](https://github.com/asmtanjimhassan/the-daily-keep/releases/latest/download/the-daily-keep.zip) and extract it.
3. Double-click `setup.pyw` and follow the setup window.
4. Open **The Daily Keep** from the desktop icon or Start menu.

### Linux

```bash
sudo apt install python3-tk        # Debian or Ubuntu
git clone https://github.com/asmtanjimhassan/the-daily-keep
cd the-daily-keep
python3 setup.pyw
```

### Run without installing

```bash
python run.py                      # use python3 on Linux
```

The app opens at `http://127.0.0.1:8765`.

## Quick Start

1. Paste a link into the top bar and click **Add link**.
2. Add tags and save.
3. Use **Professors**, **Programs** and **Universities** to track applications.
4. Drag **Save to Keep** (under **Data**) to your bookmarks bar.
5. Stop the app from **About → Quit The Daily Keep**.

## Your Data

| Item | Default location |
|---|---|
| Data file | `KeepData/keep-data.json` in your home folder |
| Backups | `KeepData/backups/` (newest 10 kept) |

You can choose another folder during setup. The data file is plain text and **not encrypted**, so do not store passwords in it. The app contacts a website only to read the title of a link you add.

To move to another computer, use **Data → Export data**, then **Import data** there.

## Project Structure

```
├── setup.pyw          Graphical installer
├── uninstall.pyw      Graphical uninstaller
├── run.py             Starts the app
├── keep/              Python package (server, storage, titles, browser)
└── static/            HTML, CSS, JavaScript and logo
```

## Uninstall

Double-click `uninstall.pyw` (on Linux, run `python3 uninstall.pyw`). Your data is kept unless you choose to delete it.

## Troubleshooting

| Problem | Solution |
|---|---|
| Python is not recognized | Reinstall Python and tick **Add python.exe to PATH**. |
| Setup window does not open | Install Tkinter (see Installation). |
| The app does not start | Check `error.log` in your data folder. |
| A link's title is missing | The site may block automated requests. Type the title yourself. |

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
