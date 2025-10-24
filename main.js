const { app, BrowserWindow, screen, globalShortcut, ipcMain } = require('electron');
const path = require('path');

// Disable GPU acceleration to prevent GPU errors (overlays don't need it)
app.commandLine.appendSwitch('disable-gpu');
app.commandLine.appendSwitch('disable-gpu-compositing');

let controlPanel = null;
let crosshairWindow = null;
let gridWindows = new Map(); // Map of display id -> window
let measurementWindow = null;

// App state
let appState = {
  crosshairVisible: true,
  gridVisible: true,
  measureMode: false,
  useRawPixels: true,
  gridColor: { r: 255, g: 0, b: 0, a: 128 },
  gridSpacing: 100,
  measurements: []
};

function createControlPanel() {
  controlPanel = new BrowserWindow({
    width: 280,
    height: 300,
    frame: false,
    transparent: true,
    alwaysOnTop: true,
    skipTaskbar: true,
    resizable: false,
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false
    }
  });

  controlPanel.loadFile(path.join(__dirname, 'src', 'control-panel.html'));
  controlPanel.setPosition(20, 20);

  // Keep window always on top
  controlPanel.setAlwaysOnTop(true, 'floating');
  controlPanel.setVisibleOnAllWorkspaces(true);

  controlPanel.on('closed', () => {
    app.quit();
  });
}

function createCrosshairWindow(display) {
  const { bounds } = display;
  
  const window = new BrowserWindow({
    x: bounds.x,
    y: bounds.y,
    width: bounds.width,
    height: bounds.height,
    transparent: true,
    frame: false,
    alwaysOnTop: true,
    skipTaskbar: true,
    resizable: false,
    focusable: false,
    hasShadow: false,
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false
    }
  });

  // Make window click-through
  window.setIgnoreMouseEvents(true, { forward: true });
  window.setAlwaysOnTop(true, 'screen-saver');
  window.setVisibleOnAllWorkspaces(true);

  window.loadFile(path.join(__dirname, 'src', 'crosshair.html'));
  
  // Listen for when the page is loaded
  window.webContents.on('did-finish-load', () => {
    console.log('[MAIN] Crosshair window loaded');
  });
  
  // Forward console messages from crosshair to terminal (only in dev)
  if (process.env.NODE_ENV === 'development') {
    window.webContents.on('console-message', (event, level, message, line, sourceId) => {
      console.log(`[CROSSHAIR RENDERER] ${message}`);
    });
  }

  return window;
}

function createMeasurementOverlay() {
  // Create a full-screen overlay that captures mouse clicks for measurement
  const displays = screen.getAllDisplays();
  let combinedBounds = displays[0].bounds;
  
  // Calculate combined bounds for all displays
  displays.forEach(display => {
    const { x, y, width, height } = display.bounds;
    const right = x + width;
    const bottom = y + height;
    const currentRight = combinedBounds.x + combinedBounds.width;
    const currentBottom = combinedBounds.y + combinedBounds.height;
    
    combinedBounds.x = Math.min(combinedBounds.x, x);
    combinedBounds.y = Math.min(combinedBounds.y, y);
    combinedBounds.width = Math.max(currentRight, right) - combinedBounds.x;
    combinedBounds.height = Math.max(currentBottom, bottom) - combinedBounds.y;
  });
  
  measurementWindow = new BrowserWindow({
    x: combinedBounds.x,
    y: combinedBounds.y,
    width: combinedBounds.width,
    height: combinedBounds.height,
    transparent: true,
    frame: false,
    alwaysOnTop: true,
    skipTaskbar: true,
    resizable: false,
    hasShadow: false,
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false
    }
  });

  // Set measurement window above crosshair but below grid
  measurementWindow.setAlwaysOnTop(true, 'pop-up-menu');
  measurementWindow.setVisibleOnAllWorkspaces(true);

  measurementWindow.loadFile(path.join(__dirname, 'src', 'measurement.html'));
  
  // Temporarily hide grid windows during measurement for better visibility
  gridWindows.forEach(window => {
    if (!window.isDestroyed()) {
      window.hide();
    }
  });
  
  // Show instruction
  if (controlPanel && !controlPanel.isDestroyed()) {
    controlPanel.webContents.send('measure-started');
  }
}

function createGridWindow(display) {
  const { bounds } = display;
  
  const window = new BrowserWindow({
    x: bounds.x,
    y: bounds.y,
    width: bounds.width,
    height: bounds.height,
    transparent: true,
    frame: false,
    alwaysOnTop: true,
    skipTaskbar: true,
    resizable: false,
    focusable: false,
    hasShadow: false,
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false
    }
  });

  // Make window click-through
  window.setIgnoreMouseEvents(true, { forward: true });
  window.setAlwaysOnTop(true, 'screen-saver');
  window.setVisibleOnAllWorkspaces(true);

  window.loadFile(path.join(__dirname, 'src', 'grid.html'));

  // Send grid configuration once loaded
  window.webContents.on('did-finish-load', () => {
    window.webContents.send('config-update', {
      spacing: appState.gridSpacing,
      color: appState.gridColor,
      bounds: bounds
    });
  });

  return window;
}

function updateAllGrids() {
  gridWindows.forEach((window, displayId) => {
    if (!window.isDestroyed()) {
      const displays = screen.getAllDisplays();
      const display = displays.find(d => d.id === displayId);
      if (display) {
        window.webContents.send('config-update', {
          spacing: appState.gridSpacing,
          color: appState.gridColor,
          bounds: display.bounds
        });
      }
    }
  });
}

function setupMultiMonitorGrids(selectedDisplayIds = null) {
  // Close existing grid windows
  gridWindows.forEach(window => {
    if (!window.isDestroyed()) {
      window.close();
    }
  });
  gridWindows.clear();

  // Create grid windows for selected displays
  const displays = screen.getAllDisplays();
  const displaysToUse = selectedDisplayIds 
    ? displays.filter(d => selectedDisplayIds.includes(d.id))
    : [screen.getPrimaryDisplay()]; // Default to primary display

  displaysToUse.forEach(display => {
    const gridWindow = createGridWindow(display);
    gridWindows.set(display.id, gridWindow);
    if (!appState.gridVisible) {
      gridWindow.hide();
    }
  });
}

function registerGlobalShortcuts() {
  // F10 - Toggle crosshair
  globalShortcut.register('F10', () => {
    appState.crosshairVisible = !appState.crosshairVisible;
    if (crosshairWindow && !crosshairWindow.isDestroyed()) {
      if (appState.crosshairVisible) {
        crosshairWindow.show();
      } else {
        crosshairWindow.hide();
      }
    }
    if (controlPanel && !controlPanel.isDestroyed()) {
      controlPanel.webContents.send('state-update', appState);
    }
  });

  // F11 - Toggle grid
  globalShortcut.register('F11', () => {
    appState.gridVisible = !appState.gridVisible;
    gridWindows.forEach(window => {
      if (!window.isDestroyed()) {
        if (appState.gridVisible) {
          window.show();
        } else {
          window.hide();
        }
      }
    });
    if (controlPanel && !controlPanel.isDestroyed()) {
      controlPanel.webContents.send('state-update', appState);
    }
  });

  // ESC - Exit application
  globalShortcut.register('Escape', () => {
    app.quit();
  });
}

// IPC Handlers
ipcMain.on('toggle-crosshair', (event, visible) => {
  appState.crosshairVisible = visible;
  if (crosshairWindow && !crosshairWindow.isDestroyed()) {
    if (visible) {
      crosshairWindow.show();
    } else {
      crosshairWindow.hide();
    }
  }
});

ipcMain.on('toggle-grid', (event, visible) => {
  appState.gridVisible = visible;
  gridWindows.forEach(window => {
    if (!window.isDestroyed()) {
      if (visible) {
        window.show();
      } else {
        window.hide();
      }
    }
  });
});

ipcMain.on('set-grid-color', (event, color) => {
  appState.gridColor = color;
  updateAllGrids();
});

ipcMain.on('set-grid-spacing', (event, spacing) => {
  appState.gridSpacing = spacing;
  updateAllGrids();
});

ipcMain.on('toggle-coordinate-mode', (event, useRaw) => {
  appState.useRawPixels = useRaw;
  if (crosshairWindow && !crosshairWindow.isDestroyed()) {
    crosshairWindow.webContents.send('coordinate-mode', useRaw);
  }
});

ipcMain.on('get-displays', (event) => {
  const displays = screen.getAllDisplays().map(d => ({
    id: d.id,
    label: d.label || `Display ${d.id}`,
    bounds: d.bounds,
    scaleFactor: d.scaleFactor,
    isPrimary: d.bounds.x === 0 && d.bounds.y === 0
  }));
  event.reply('displays-list', displays);
});

ipcMain.on('select-displays', (event, displayIds) => {
  setupMultiMonitorGrids(displayIds);
});

ipcMain.on('toggle-measure-mode', (event, enabled) => {
  appState.measureMode = enabled;
  if (enabled) {
    createMeasurementOverlay();
  } else {
    if (measurementWindow && !measurementWindow.isDestroyed()) {
      measurementWindow.close();
      measurementWindow = null;
    }
    // Restore grid visibility when canceling
    if (appState.gridVisible) {
      gridWindows.forEach(window => {
        if (!window.isDestroyed()) {
          window.show();
        }
      });
    }
  }
});

ipcMain.on('add-measurement', (event, measurement) => {
  console.log('[MAIN] Received measurement:', measurement);
  appState.measurements.push(measurement);
  console.log('[MAIN] Stored in appState, total:', appState.measurements.length);
  
  if (crosshairWindow && !crosshairWindow.isDestroyed() && crosshairWindow.webContents) {
    console.log('[MAIN] Sending to crosshair window...');
    crosshairWindow.webContents.send('add-measurement', measurement);
    console.log('[MAIN] Sent!');
  } else {
    console.log('[MAIN] ERROR: Cannot send to crosshair window');
  }
  
  // Turn off measure mode after adding measurement
  appState.measureMode = false;
  if (measurementWindow && !measurementWindow.isDestroyed()) {
    measurementWindow.close();
    measurementWindow = null;
  }
  // Restore grid visibility
  if (appState.gridVisible) {
    gridWindows.forEach(window => {
      if (!window.isDestroyed()) {
        window.show();
      }
    });
  }
  if (controlPanel && !controlPanel.isDestroyed()) {
    controlPanel.webContents.send('measure-complete');
  }
});

ipcMain.on('clear-measurements', (event) => {
  appState.measurements = [];
  if (crosshairWindow && !crosshairWindow.isDestroyed()) {
    crosshairWindow.webContents.send('clear-measurements');
  }
});

ipcMain.on('exit-app', () => {
  app.quit();
});

ipcMain.on('request-state', (event) => {
  event.reply('state-update', appState);
});

// App lifecycle
app.whenReady().then(() => {
  createControlPanel();
  
  // Create crosshair for primary display
  const primaryDisplay = screen.getPrimaryDisplay();
  crosshairWindow = createCrosshairWindow(primaryDisplay);
  
  // Create grid for primary display by default
  setupMultiMonitorGrids();

  // Register global shortcuts
  registerGlobalShortcuts();

  // Handle display changes
  screen.on('display-added', () => {
    // Optionally recreate windows for new display
  });

  screen.on('display-removed', () => {
    // Clean up windows for removed display
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('will-quit', () => {
  // Unregister all shortcuts
  globalShortcut.unregisterAll();
});

app.on('activate', () => {
  if (BrowserWindow.getAllWindows().length === 0) {
    createControlPanel();
  }
});

