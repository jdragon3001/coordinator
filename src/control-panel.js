const { ipcRenderer } = require('electron');

// State
let isCollapsed = false;
let isMeasuring = false;
let useRawPixels = true;
let availableDisplays = [];

// Elements
const collapseBtn = document.getElementById('collapseBtn');
const content = document.getElementById('content');
const toggleCrosshairBtn = document.getElementById('toggleCrosshair');
const toggleGridBtn = document.getElementById('toggleGrid');
const toggleModeBtn = document.getElementById('toggleMode');
const measureBtn = document.getElementById('measureBtn');
const clearMeasureBtn = document.getElementById('clearMeasure');
const exitBtn = document.getElementById('exitBtn');
const colorPicker = document.getElementById('colorPicker');
const settingsBtn = document.getElementById('settingsBtn');
const monitorsBtn = document.getElementById('monitorsBtn');

// Modals
const settingsModal = document.getElementById('settingsModal');
const settingsOk = document.getElementById('settingsOk');
const settingsCancel = document.getElementById('settingsCancel');
const spacingSlider = document.getElementById('spacingSlider');
const spacingInput = document.getElementById('spacingInput');

const monitorsModal = document.getElementById('monitorsModal');
const monitorsOk = document.getElementById('monitorsOk');
const monitorsCancel = document.getElementById('monitorsCancel');
const monitorsList = document.getElementById('monitorsList');

// Collapse functionality
collapseBtn.addEventListener('click', () => {
  isCollapsed = !isCollapsed;
  if (isCollapsed) {
    content.classList.add('collapsed');
    collapseBtn.textContent = '+';
  } else {
    content.classList.remove('collapsed');
    collapseBtn.textContent = '−';
  }
});

// Toggle crosshair
let crosshairVisible = true;
toggleCrosshairBtn.addEventListener('click', () => {
  crosshairVisible = !crosshairVisible;
  toggleCrosshairBtn.textContent = crosshairVisible ? 'Hide Crosshair' : 'Show Crosshair';
  ipcRenderer.send('toggle-crosshair', crosshairVisible);
});

// Toggle grid
let gridVisible = true;
toggleGridBtn.addEventListener('click', () => {
  gridVisible = !gridVisible;
  toggleGridBtn.textContent = gridVisible ? 'Hide Grid' : 'Show Grid';
  ipcRenderer.send('toggle-grid', gridVisible);
});

// Toggle coordinate mode
toggleModeBtn.addEventListener('click', () => {
  useRawPixels = !useRawPixels;
  toggleModeBtn.textContent = useRawPixels ? 'Raw Pixels' : 'Logical Coords';
  toggleModeBtn.classList.toggle('active');
  ipcRenderer.send('toggle-coordinate-mode', useRawPixels);
});

// Measure mode
measureBtn.addEventListener('click', () => {
  isMeasuring = !isMeasuring;
  measureBtn.classList.toggle('active', isMeasuring);
  ipcRenderer.send('toggle-measure-mode', isMeasuring);
});

// Listen for measurement complete
ipcRenderer.on('measure-complete', () => {
  isMeasuring = false;
  measureBtn.classList.remove('active');
});

// Clear measurements
clearMeasureBtn.addEventListener('click', () => {
  ipcRenderer.send('clear-measurements');
});

// Exit
exitBtn.addEventListener('click', () => {
  ipcRenderer.send('exit-app');
});

// Color picker
colorPicker.addEventListener('click', (e) => {
  const rect = colorPicker.getBoundingClientRect();
  const x = e.clientX - rect.left;
  const ratio = x / rect.width;
  const hue = Math.round(ratio * 360);
  
  // Convert HSL to RGB
  const h = hue / 360;
  const s = 1;
  const l = 0.5;
  
  let r, g, b;
  if (s === 0) {
    r = g = b = l;
  } else {
    const hue2rgb = (p, q, t) => {
      if (t < 0) t += 1;
      if (t > 1) t -= 1;
      if (t < 1/6) return p + (q - p) * 6 * t;
      if (t < 1/2) return q;
      if (t < 2/3) return p + (q - p) * (2/3 - t) * 6;
      return p;
    };
    const q = l < 0.5 ? l * (1 + s) : l + s - l * s;
    const p = 2 * l - q;
    r = hue2rgb(p, q, h + 1/3);
    g = hue2rgb(p, q, h);
    b = hue2rgb(p, q, h - 1/3);
  }
  
  const color = {
    r: Math.round(r * 255),
    g: Math.round(g * 255),
    b: Math.round(b * 255),
    a: 128
  };
  
  ipcRenderer.send('set-grid-color', color);
});

// Settings modal
settingsBtn.addEventListener('click', () => {
  settingsModal.classList.add('active');
});

settingsOk.addEventListener('click', () => {
  const spacing = parseInt(spacingInput.value);
  ipcRenderer.send('set-grid-spacing', spacing);
  settingsModal.classList.remove('active');
});

settingsCancel.addEventListener('click', () => {
  settingsModal.classList.remove('active');
});

// Sync slider and input
spacingSlider.addEventListener('input', () => {
  spacingInput.value = spacingSlider.value;
});

spacingInput.addEventListener('input', () => {
  const value = Math.max(10, Math.min(1000, parseInt(spacingInput.value) || 10));
  spacingSlider.value = value;
  spacingInput.value = value;
});

// Monitors modal
monitorsBtn.addEventListener('click', () => {
  ipcRenderer.send('get-displays');
});

ipcRenderer.on('displays-list', (event, displays) => {
  availableDisplays = displays;
  monitorsList.innerHTML = '';
  
  displays.forEach((display) => {
    const item = document.createElement('div');
    item.className = 'checkbox-item';
    
    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.id = `display-${display.id}`;
    checkbox.value = display.id;
    checkbox.checked = true; // Default to all checked
    
    const label = document.createElement('label');
    label.htmlFor = `display-${display.id}`;
    label.textContent = `${display.label} – ${display.bounds.width}×${display.bounds.height}`;
    
    item.appendChild(checkbox);
    item.appendChild(label);
    monitorsList.appendChild(item);
  });
  
  monitorsModal.classList.add('active');
});

monitorsOk.addEventListener('click', () => {
  const selectedIds = Array.from(monitorsList.querySelectorAll('input:checked'))
    .map(cb => parseInt(cb.value));
  ipcRenderer.send('select-displays', selectedIds);
  monitorsModal.classList.remove('active');
});

monitorsCancel.addEventListener('click', () => {
  monitorsModal.classList.remove('active');
});

// Listen for state updates from main process
ipcRenderer.on('state-update', (event, state) => {
  crosshairVisible = state.crosshairVisible;
  gridVisible = state.gridVisible;
  useRawPixels = state.useRawPixels;
  
  toggleCrosshairBtn.textContent = crosshairVisible ? 'Hide Crosshair' : 'Show Crosshair';
  toggleGridBtn.textContent = gridVisible ? 'Hide Grid' : 'Show Grid';
  toggleModeBtn.textContent = useRawPixels ? 'Raw Pixels' : 'Logical Coords';
});

// Request initial state
ipcRenderer.send('request-state');

