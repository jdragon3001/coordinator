# Quick Start Guide - Screen Coords (Electron)

## For Users

### Download and Run (Coming Soon)
1. Go to [Releases](https://github.com/jdragon3001/coordinator/releases)
2. Download the version for your OS:
   - **Windows**: `Screen-Coords-Setup-1.0.0.exe` (installer) or `Screen-Coords-1.0.0.exe` (portable)
   - **macOS**: `Screen-Coords-1.0.0.dmg`
   - **Linux**: `Screen-Coords-1.0.0.AppImage` (or `.deb`, `.rpm`)
3. Run the installer or portable version
4. Launch Screen Coords

## For Developers

### Prerequisites
- **Node.js** 16+ (https://nodejs.org/)
- **npm** (comes with Node.js)
- **Git** (optional, for cloning)

### Setup (5 minutes)

```bash
# 1. Clone or download the repository
git clone https://github.com/jdragon3001/coordinator.git
cd screen-coords

# 2. Install dependencies (this will take a minute)
npm install

# 3. Run in development mode
npm start
```

That's it! The app should launch with:
- Control panel in the top-left
- Crosshair following your mouse
- Grid overlay on your screen

### Building Executables

```bash
# Build for your current platform
npm run build

# Output will be in dist/ folder
# Windows: dist/Screen Coords Setup 1.0.0.exe
# macOS: dist/Screen Coords-1.0.0.dmg
# Linux: dist/Screen Coords-1.0.0.AppImage
```

### Project Structure Quick Reference

```
screen-coords/
├── main.js              # Electron main process (window management)
├── src/
│   ├── control-panel.*  # Control panel UI and logic
│   ├── crosshair.*      # Crosshair overlay rendering
│   ├── grid.*           # Grid overlay rendering
│   └── measurement.*    # Measurement tool
├── package.json         # Dependencies and scripts
└── electron-builder.yml # Build configuration
```

## Using the App

### Controls
- **Hide Crosshair** - Toggle crosshair visibility
- **Hide Grid** - Toggle grid visibility
- **Color Picker** - Click gradient to change colors
- **⚙ Settings** - Adjust grid spacing (10-1000px)
- **Measure** - Click two points to measure distance
- **Raw Pixels / Logical Coords** - Toggle coordinate system
- **Monitors…** - Select which displays show grid
- **Exit** - Close application

### Keyboard Shortcuts
- `F10` - Toggle crosshair
- `F11` - Toggle grid
- `ESC` - Exit application

### Tips
- The crosshair and grid are **click-through** - they won't interfere with other apps
- Drag the control panel anywhere on screen
- Click the **−** button to collapse the panel
- Use **Raw Pixels** mode for actual screen pixels (useful for HiDPI displays)
- Use **Logical Coords** mode for CSS/scaled coordinates

## Common Issues

### "npm: command not found"
- Install Node.js from https://nodejs.org/
- Restart your terminal after installation

### Build fails with icon errors
- Icons are optional for testing
- See `assets/ICONS-NEEDED.md` for icon requirements
- Or comment out icon lines in `package.json` temporarily

### Crosshair not following mouse smoothly
- This is normal - it updates at 60 FPS
- Check if other overlays are interfering

### Grid not showing on all monitors
- Click **Monitors…** button in control panel
- Check the displays you want grid on
- Click OK

## Development Workflow

```bash
# Run in dev mode (with live reload)
npm start

# Make changes to files in src/
# Save and restart npm start to see changes

# When ready to test as built app
npm run build
```

## Next Steps

- Read [README.md](README.md) for full documentation
- Check [STRUCTURE.md](STRUCTURE.md) for architecture details
- See [cmds.md](cmds.md) for all available commands
- Review [nextsteps/](nextsteps/) for development plans

## Need Help?

- Check existing [Issues](https://github.com/jdragon3001/coordinator/issues)
- Create a new issue if you find a bug
- Submit pull requests for improvements

---

**Happy Coordinating!** 🎯

