# Screen Coords

A desktop application that displays a crosshair overlay on your screen for tracking pixel coordinates. Built with Electron.

**Status:** working prototype. The Windows build is the one that has been built and used; macOS and Linux configs are included but untested. No pre-built releases yet. A legacy Python/Tk version is kept in the repo (`main.py`, `crosshair_overlay.py`).

## Features

- **Real-time Coordinate Tracking** - Crosshair follows your mouse with live coordinate display
- **Grid Overlay** - Customizable static grid with adjustable spacing and color
- **Multi-Monitor Support** - Choose which displays to show overlays on
- **Measurement Tool** - Click-and-drag to measure distances between points
- **Coordinate Modes** - Toggle between raw (physical) and logical (scaled) pixels
- **Click-through Overlays** - Won't interfere with clicking on applications underneath
- **Global Hotkeys** - F10 (toggle crosshair), F11 (toggle grid), ESC (exit)
- **Customizable Colors** - Gradient color picker for grid and crosshair
- **Always-on-Top** - Control panel and overlays stay visible

## Installation

### For Users (Download Binaries)

No pre-built binaries are published yet; build from source below.

- **Windows**: `.exe` installer or portable `.exe`
- **macOS**: `.dmg` installer
- **Linux**: `.AppImage`, `.deb`, or `.rpm`

### For Developers (Build from Source)

1. **Clone the repository**:
   ```bash
   git clone https://github.com/jdragon3001/coordinator.git
   cd coordinator
   ```

2. **Install Node.js dependencies**:
   ```bash
   npm install
   ```

3. **Run in development mode**:
   ```bash
   npm start
   ```

4. **Build for distribution**:
   ```bash
   # Build for current platform
   npm run build
   
   # Build for all platforms (Windows, macOS, Linux)
   npm run build:all
   ```

## Usage

1. **Launch the application** - The control panel will appear with the crosshair and grid overlays
2. **Move your mouse** - The crosshair follows your cursor and displays coordinates
3. **Control Panel Features**:
   - **Hide Crosshair/Grid** - Toggle visibility of overlays
   - **Color Picker** - Click the gradient bar to change grid/crosshair color
   - **Settings (⚙)** - Adjust grid spacing (10-1000 pixels)
   - **Measure** - Click two points to measure distance
   - **Raw Pixels / Logical Coords** - Toggle coordinate system
   - **Monitors…** - Select which displays show grid overlays
   - **Exit** - Close the application

4. **Keyboard Shortcuts**:
   - `F10` - Toggle crosshair visibility
   - `F11` - Toggle grid visibility
   - `ESC` - Exit application

## Technology Stack

- **Electron** - Cross-platform desktop framework
- **Node.js** - Runtime environment
- **HTML5 Canvas** - High-performance rendering
- **electron-builder** - Packaging and distribution

## Development

### Project Structure

```
coordinator/
├── main.js                 # Electron main process
├── src/
│   ├── control-panel.html  # Control panel UI
│   ├── control-panel.js    # Control panel logic
│   ├── crosshair.html      # Crosshair overlay
│   ├── crosshair.js        # Crosshair rendering
│   ├── grid.html           # Grid overlay
│   ├── grid.js             # Grid rendering
│   ├── measurement.html    # Measurement tool UI
│   └── measurement.js      # Measurement logic
├── assets/                 # Icon files
├── package.json            # Project metadata
└── electron-builder.yml    # Build configuration
```

### Legacy Python Version

The original Python/PyQt5 implementation is available in the repository history. See `main.py` and `crosshair_overlay.py` for the Python version.

## Building Releases

```bash
# Windows
npm run build

# macOS (requires macOS)
electron-builder --mac

# Linux
electron-builder --linux
```

Binaries will be output to the `dist/` directory.

## License

MIT License - See [LICENSE](LICENSE) for details

## Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests

## Changelog

### v1.0.0 (2025-10-17)
- Converted from Python/PyQt5 to Electron
- Added multi-monitor support
- Implemented measurement tool
- Added customizable grid spacing and colors
- Global hotkeys support
- Cross-platform builds 