const { ipcRenderer } = require('electron');

const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');

let gridSpacing = 100;
let gridColor = { r: 255, g: 0, b: 0, a: 128 };

// Set canvas size to match window
function resizeCanvas() {
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
  drawGrid();
}

resizeCanvas();
window.addEventListener('resize', resizeCanvas);

// Draw grid
function drawGrid() {
  // Clear canvas
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  
  // Set grid style
  ctx.strokeStyle = `rgba(${gridColor.r}, ${gridColor.g}, ${gridColor.b}, ${gridColor.a / 255})`;
  ctx.lineWidth = 1;
  
  // Draw vertical lines
  for (let x = 0; x < canvas.width; x += gridSpacing) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, canvas.height);
    ctx.stroke();
  }
  
  // Draw horizontal lines
  for (let y = 0; y < canvas.height; y += gridSpacing) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(canvas.width, y);
    ctx.stroke();
  }
}

// Listen for configuration updates
ipcRenderer.on('config-update', (event, config) => {
  if (config.spacing !== undefined) {
    gridSpacing = config.spacing;
  }
  if (config.color !== undefined) {
    gridColor = config.color;
  }
  drawGrid();
});

// Initial draw
drawGrid();


