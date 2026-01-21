# NUL Remover

[한국어](README_KO.md)

A Windows utility that automatically detects and removes NUL files.

## Why this tool?

When using [Claude Code](https://docs.anthropic.com/en/docs/claude-code) (Anthropic's CLI coding assistant) on Windows, NUL files are sometimes accidentally created in project directories. These files can interfere with git operations and other development tools. This utility was created to automatically detect and clean up these problematic files.

## What is a NUL file?

On Windows, `NUL` is a reserved device name (like `CON`, `PRN`, `AUX`). Sometimes, due to bugs or improper file operations, files named "nul" are created in directories. These files can cause issues with certain applications and are difficult to delete through normal means.

NUL Remover automatically scans specified folders and safely removes these problematic files.

## Features

- **Automatic Scanning**: Periodically scans watch folders for NUL files
- **Manual Scan**: Scan immediately with one click
- **System Tray**: Runs quietly in the background
- **Watch/Exclude Folders**: Configure which folders to monitor and which to skip
- **Notifications**: Toast notifications when files are found and deleted
- **Logging**: Detailed logs of all operations
- **Multi-language**: English and Korean support
- **Auto-start**: Option to start with Windows
- **Configurable**: Adjust scan interval, notification settings, and more

## Installation

### Download

Download the latest release from the [Releases](https://github.com/happymaj11r/nul-remover/releases) page.

### From Source

Requirements:
- Python 3.11+
- [uv](https://github.com/astral-sh/uv) (recommended) or pip

```bash
# Clone the repository
git clone https://github.com/happymaj11r/nul-remover.git
cd nul-remover

# Install dependencies
uv sync

# Run the application
uv run nul-remover
```

## Usage

1. **Add Watch Folders**: Click "Settings" and add folders you want to monitor
2. **Start Scanning**: Click "Start" to begin automatic periodic scanning
3. **Manual Scan**: Click "Scan Now" for immediate scanning
4. **System Tray**: Close the window to minimize to system tray

### Settings

| Setting | Description |
|---------|-------------|
| Watch Folders | Folders to scan for NUL files |
| Exclude Folders | Subfolders to skip during scanning |
| Scan Interval | Time between automatic scans (in minutes) |
| Start with Windows | Auto-start when Windows boots |
| Start Minimized | Start minimized to system tray |
| Auto-start Scheduler | Automatically begin scanning on launch |
| Show Notifications | Display toast notifications |
| Log File | Path to the log file |
| Language | English / Korean |

## Configuration

Settings are stored in `~/.nul_remover/config.json`

Logs are stored in `~/.nul_remover/logs/nul_remover.log` by default

## Building

To build a standalone executable:

```bash
uv run pyinstaller nul_remover.spec
```

The executable will be created in the `dist` folder.

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
