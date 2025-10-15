# Screen Coordinates App

A simple application that displays a red crosshair on your screen which you can position anywhere to get the pixel coordinates. It also includes a static grid overlay for easier reference.

## Features

- Movable red crosshair overlay
- Static red grid overlay for reference
- Real-time display of pixel coordinates (using top-left origin)
- Always-on-top window
- Minimal interface
- Click-through capability (won't interfere with clicking on applications underneath)
- Control panel to toggle crosshair and grid visibility

## Requirements

- Python 3.8+
- PyQt5 or PyQt6

Recommended: Conda with Python 3.11 for best compatibility with current requirements.

## Installation

1. Clone this repository:
   ```
   git clone https://github.com/jdragon3001/coordinator.git
   cd screen-coords
   ```

2. (Recommended) Create and activate a conda environment, then install dependencies:
   ```
   conda create -n coordinator python=3.11 -y
   conda activate coordinator
   pip install -r requirements.txt
   ```

## Usage

Run the application:
```
python main.py
```

- The crosshair will display across your entire screen
- A static grid will display across your entire screen
- Move your mouse to position the crosshair
- The current pixel coordinates will be displayed next to the cursor
- Use the control panel to toggle the crosshair, grid, or exit the application
- Press F10 to quickly toggle the crosshair visibility
- Press F11 to quickly toggle the grid visibility
- Press ESC to exit the application
- Both the crosshair and grid allow click-through, so you can interact with applications underneath them

## Build (Windows)

Using PyInstaller (optional):

```
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --name ScreenCoords --icon assets/icon.ico main.py
```

## License

MIT 