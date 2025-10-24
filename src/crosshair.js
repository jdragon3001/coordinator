const { ipcRenderer } = require('electron');

const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');

let mouseX = 0;
let mouseY = 0;
let useRawPixels = true;
let crosshairColor = { r: 255, g: 0, b: 0, a: 255 };
let measurements = [];

// Set canvas size to match window
function resizeCanvas() {
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
}

resizeCanvas();
window.addEventListener('resize', resizeCanvas);

// Track mouse position using window mouse events
document.addEventListener('mousemove', (e) => {
  mouseX = e.clientX;
  mouseY = e.clientY;
});

// Continuous draw loop
function animate() {
  draw();
  requestAnimationFrame(animate);
}

animate();

// Draw function
function draw() {
  // Clear canvas
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  
  // Calculate coordinates relative to this window
  const localX = mouseX;
  const localY = mouseY;
  
  // Draw crosshair lines
  ctx.strokeStyle = `rgba(${crosshairColor.r}, ${crosshairColor.g}, ${crosshairColor.b}, ${crosshairColor.a / 255})`;
  ctx.lineWidth = 1;
  
  // Horizontal line
  ctx.beginPath();
  ctx.moveTo(0, localY);
  ctx.lineTo(canvas.width, localY);
  ctx.stroke();
  
  // Vertical line
  ctx.beginPath();
  ctx.moveTo(localX, 0);
  ctx.lineTo(localX, canvas.height);
  ctx.stroke();
  
  // Calculate and display coordinates
  let displayX = localX;
  let displayY = localY;
  
  if (useRawPixels) {
    // Get scale factor for HiDPI displays
    const scaleFactor = window.devicePixelRatio || 1;
    displayX = Math.round(localX * scaleFactor);
    displayY = Math.round(localY * scaleFactor);
  } else {
    displayX = Math.round(localX);
    displayY = Math.round(localY);
  }
  
  // Draw coordinate label
  const coordText = `X: ${displayX}, Y: ${displayY}${useRawPixels ? ' (raw)' : ''}`;
  ctx.font = 'bold 12px "Segoe UI", sans-serif';
  
  // Measure text for background box
  const textMetrics = ctx.measureText(coordText);
  const textWidth = textMetrics.width;
  const textHeight = 16;
  const padding = 8;
  
  let labelX = localX + 12;
  let labelY = localY + 12;
  
  // Adjust if too close to edges
  if (labelX + textWidth + padding * 2 > canvas.width) {
    labelX = localX - textWidth - padding * 2 - 12;
  }
  if (labelY + textHeight + padding > canvas.height) {
    labelY = localY - textHeight - padding - 12;
  }
  
  // Draw shadow
  ctx.fillStyle = 'rgba(0, 0, 0, 0.6)';
  ctx.fillRect(labelX + 1, labelY + 1, textWidth + padding * 2, textHeight + padding);
  
  // Draw background
  ctx.fillStyle = 'rgba(0, 0, 0, 0.85)';
  ctx.fillRect(labelX, labelY, textWidth + padding * 2, textHeight + padding);
  
  // Draw text
  ctx.fillStyle = 'white';
  ctx.fillText(coordText, labelX + padding, labelY + textHeight + 2);
  
  // Draw measurement lines (always on top of crosshair)
  if (measurements.length > 0) {
    ctx.save();
    ctx.strokeStyle = 'rgba(255, 220, 50, 1)';
    ctx.lineWidth = 4;
    ctx.fillStyle = 'rgba(255, 220, 50, 1)';
    ctx.setLineDash([]);
    
    measurements.forEach(({ start, end }) => {
      // Use coordinates as-is (they're already screen coordinates)
      const localStart = start;
      const localEnd = end;
      
      // Draw line
      ctx.beginPath();
      ctx.moveTo(localStart.x, localStart.y);
      ctx.lineTo(localEnd.x, localEnd.y);
      ctx.stroke();
      
      // Draw endpoint circles
      ctx.beginPath();
      ctx.arc(localStart.x, localStart.y, 6, 0, Math.PI * 2);
      ctx.fill();
      
      ctx.beginPath();
      ctx.arc(localEnd.x, localEnd.y, 6, 0, Math.PI * 2);
      ctx.fill();
      
      // Calculate distance
      const dx = localEnd.x - localStart.x;
      const dy = localEnd.y - localStart.y;
      let distance = Math.sqrt(dx * dx + dy * dy);
      
      if (useRawPixels) {
        const scaleFactor = window.devicePixelRatio || 1;
        distance = distance * scaleFactor;
      }
      
      distance = Math.round(distance);
      
      // Draw distance label
      const midX = (localStart.x + localEnd.x) / 2;
      const midY = (localStart.y + localEnd.y) / 2;
      const distText = `${distance}px`;
      
      ctx.font = 'bold 13px "Segoe UI", sans-serif';
      const distMetrics = ctx.measureText(distText);
      const distWidth = distMetrics.width;
      
      // Shadow for label
      ctx.fillStyle = 'rgba(0, 0, 0, 0.6)';
      ctx.fillRect(midX - distWidth / 2 - 7, midY - 11, distWidth + 14, 22);
      
      // Background for label
      ctx.fillStyle = 'rgba(0, 0, 0, 0.9)';
      ctx.fillRect(midX - distWidth / 2 - 6, midY - 10, distWidth + 12, 20);
      
      // Text
      ctx.fillStyle = 'white';
      ctx.fillText(distText, midX - distWidth / 2, midY + 4);
    });
    
    ctx.restore();
  }
}

// Listen for coordinate mode changes
ipcRenderer.on('coordinate-mode', (event, useRaw) => {
  useRawPixels = useRaw;
});

// Listen for add measurement
ipcRenderer.on('add-measurement', (event, measurement) => {
  console.log('[CROSSHAIR] Received measurement!', measurement);
  measurements.push(measurement);
  console.log('[CROSSHAIR] Total measurements:', measurements.length);
});

// Send ready message when loaded
window.addEventListener('DOMContentLoaded', () => {
  console.log('[CROSSHAIR] Crosshair ready and listening for measurements');
});

// Listen for clear measurements
ipcRenderer.on('clear-measurements', () => {
  measurements = [];
});

