<p align="left">
  <a href="README.md">English</a> |
  <a href="mt_README.md">Maltese</a>
</p>

<p align="center">
  <img src="assets/icons/bugsquadicon.png" alt="BugSqaudLauncher icon" width="112" height="112">
</p>

<h1 align="center">BugSqaudLauncher</h1>

<p align="center">
  A desktop workspace for launching PC games, monitoring hardware, and organizing QA diagnostics.
</p>

<p align="center">
  <a href="https://discord.gg/Gq9uW9FxNW"><img src="https://img.shields.io/badge/Discord-Join%20the%20community-5865F2?logo=discord&amp;logoColor=white" alt="Join the BugSquadLauncher Discord community"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&amp;logoColor=white" alt="Python 3.13 or newer">
  <img src="https://img.shields.io/badge/UI-PySide6%20%2B%20QML-41CD52?logo=qt&amp;logoColor=white" alt="PySide6 and QML">
  <img src="https://img.shields.io/badge/Dependencies-uv-DE5FE9?logo=uv&amp;logoColor=white" alt="Managed with uv">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-3176A6" alt="MIT license"></a>
</p>

<p align="center">
  <a href="https://github.com/unclemelo/BugSqaudLauncher/actions/workflows/python-ci.yml"><img src="https://github.com/unclemelo/BugSqaudLauncher/actions/workflows/python-ci.yml/badge.svg?branch=main" alt="Python CI status"></a>
  <a href="https://github.com/unclemelo/BugSqaudLauncher/actions/workflows/qml-validation.yml"><img src="https://github.com/unclemelo/BugSqaudLauncher/actions/workflows/qml-validation.yml/badge.svg?branch=main" alt="QML validation status"></a>
  <a href="https://github.com/unclemelo/BugSqaudLauncher/actions/workflows/security.yml"><img src="https://github.com/unclemelo/BugSqaudLauncher/actions/workflows/security.yml/badge.svg?branch=main" alt="Security workflow status"></a>
  <a href="https://github.com/unclemelo/BugSqaudLauncher/actions/workflows/cross-platform.yml"><img src="https://github.com/unclemelo/BugSqaudLauncher/actions/workflows/cross-platform.yml/badge.svg?branch=main" alt="Cross-platform CI status"></a>
</p>

## Features

- **Game Library:** Register executable files or import installed Steam and Epic games, add cover artwork, create launch profiles for standalone games, launch through their store clients, and track process IDs, sessions, and playtime.
- **Dashboard:** See system performance and return to the most recently played game.
- **Hardware:** View available CPU, memory, and GPU utilization, temperature, clock, and memory readings. Unsupported sensors are identified in the UI.
- **Performance:** Review recent CPU, memory, and GPU utilization. Load a PresentMon CSV to view an FPS heatmap, average FPS, and 1% low.
- **Diagnostics:** Select one or more game log files to monitor appended entries, search them, and filter by severity. Selected paths are remembered locally.
- **Bug Reports:** Create structured reports, update their status, preview Markdown, and export reports as Markdown files.
- **Settings:** Configure local session-saving preferences.
- **Self-updates:** Packaged Windows builds can check GitHub Releases, download and verify the latest launcher, then restart into the updated version.

## Requirements

- Windows 10 or newer is recommended for game launching and hardware sensor support.
- Python 3.13 or newer.
- [uv](https://docs.astral.sh/uv/getting-started/installation/) for installing and running the project.
- A PresentMon CSV capture to populate the FPS heatmap. BugSquadLauncher reads capture files; it does not start PresentMon capture sessions.

## Installation

Clone the repository and sync its dependencies:

```powershell
git clone https://github.com/unclemelo/BugSqaudLauncher.git
cd BugSqaudLauncher
uv sync
```

## Run

Start the desktop application from the project directory:

```powershell
uv run python main.py
```

## Build a Windows executable

Create a standalone, windowed executable with the application icon, QML files, fonts, and QtAwesome icon fonts bundled:

```powershell
uv sync --locked --group dev
uv run pyinstaller --clean --noconfirm BugSquadLauncher.spec
```

The executable is written to `dist/BugSquadLauncher.exe`. The first launch can take longer because PyInstaller extracts its bundled Qt runtime. Share the `.exe` built for Windows; the build is platform-specific.

Windows release builds include an updater helper and SHA-256 manifest alongside the launcher. Click the download icon in the top toolbar to check for the latest GitHub release and install it. Existing installations need to install an updater-enabled release once before they can update themselves. The current Linux package does not support in-app updates.

## Getting started

1. Open **Game Library** and add a game executable. Artwork and launch profiles are optional.
2. Launch a game from its library card. The launcher records the session and updates the Dashboard's recently played game.
3. Open **Diagnostics** and select the game's `.log`, `.txt`, or other text log files to follow them while they change.
4. On **Dashboard**, choose **Load CSV…** in the FPS heatmap to inspect a PresentMon CSV capture.
5. Use **Bug Reports** to record an issue and export it for sharing with your team.

## Local data

Library records and game sessions use a local SQLite database. Bug reports and application preferences are also stored in the operating system's user data/settings locations. Game log files and PresentMon captures are read from the paths you select; the application does not upload them.

The launcher writes its own diagnostic log separately from the game log files selected in the Diagnostics page.

## Development checks

Run the existing tests and static checks from the project directory:

```powershell
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run pyright
```

## License

BugSquadLauncher is licensed under the [MIT License](LICENSE).
