const { ipcRenderer } = require('electron');

const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
const overlay = document.getElementById('overlay');
const instruction = document.getElementById('instruction');

let startPoint = null;
let currentPoint = null;
let isDragging = false;
let dragThreshold = 10; // pixels to distinguish drag from click

// Set canvas size to match window
canvas.width = window.innerWidth;
canvas.height = window.innerHeight;

// Handle mouse move for preview
document.addEventListener('mousemove', (e) => {
  if (startPoint) {
    currentPoint = { x: e.clientX, y: e.clientY };
    
    // Check if we've moved enough to be considered a drag
    const dx = currentPoint.x - startPoint.x;
    const dy = currentPoint.y - startPoint.y;
    const distance = Math.sqrt(dx * dx + dy * dy);
    
    if (distance > dragThreshold && !isDragging) {
      isDragging = true;
      instruction.textContent = 'Release to complete measurement';
    }
    
    drawPreview();
  }
});

// Handle mouse down - start measurement
overlay.addEventListener('mousedown', (e) => {
  if (!startPoint) {
    // First point
    startPoint = { x: e.clientX, y: e.clientY };
    instruction.textContent = 'Click second point or drag';
    drawPreview();
  }
});

// Handle mouse up
overlay.addEventListener('mouseup', (e) => {
  const endPoint = { x: e.clientX, y: e.clientY };
  
  if (startPoint) {
    const dx = endPoint.x - startPoint.x;
    const dy = endPoint.y - startPoint.y;
    const distance = Math.sqrt(dx * dx + dy * dy);
    
    if (isDragging && distance > 5) {
      // Drag completed
      sendMeasurement(startPoint, endPoint);
    } else if (!isDragging && distance < dragThreshold) {
      // This was just a click, waiting for second click
      // Do nothing, keep startPoint
    } else if (!isDragging && distance >= dragThreshold) {
      // Second click far from first
      sendMeasurement(startPoint, endPoint);
    } else {
      // Reset if drag was too small
      startPoint = null;
      currentPoint = null;
      isDragging = false;
      instruction.textContent = 'Click and drag or click twice to measure';
      ctx.clearRect(0, 0, canvas.width, canvas.height);
    }
  }
});

// Handle clicks for two-click mode
overlay.addEventListener('click', (e) => {
  const clickPoint = { x: e.clientX, y: e.clientY };
  
  if (!startPoint) {
    // First click
    startPoint = clickPoint;
    instruction.textContent = 'Click second point to complete';
    drawPreview();
  } else if (!isDragging) {
    // Second click (only if not dragging)
    const dx = clickPoint.x - startPoint.x;
    const dy = clickPoint.y - startPoint.y;
    const distance = Math.sqrt(dx * dx + dy * dy);
    
    if (distance > 5) {
      sendMeasurement(startPoint, clickPoint);
    }
  }
});

function sendMeasurement(start, end) {
  console.log('Sending measurement:', start, end);
  ipcRenderer.send('add-measurement', {
    start: start,
    end: end
  });
  
  // Close this window
  window.close();
}

// Handle ESC to cancel
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    startPoint = null;
    currentPoint = null;
    ipcRenderer.send('toggle-measure-mode', false);
    window.close();
  }
});

// Handle window close
window.addEventListener('beforeunload', () => {
  if (!startPoint || !currentPoint) {
    // If measurement wasn't completed, restore grids
    ipcRenderer.send('toggle-measure-mode', false);
  }
});

// Draw preview line
function drawPreview() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  
  if (startPoint) {
    const end = currentPoint || startPoint;
    
    // Draw line
    ctx.strokeStyle = 'rgba(255, 220, 50, 1)';
    ctx.lineWidth = 3;
    ctx.setLineDash([]);
    
    ctx.beginPath();
    ctx.moveTo(startPoint.x, startPoint.y);
    ctx.lineTo(end.x, end.y);
    ctx.stroke();
    
    // Draw circles at points
    ctx.fillStyle = 'rgba(255, 220, 50, 1)';
    
    ctx.beginPath();
    ctx.arc(startPoint.x, startPoint.y, 6, 0, Math.PI * 2);
    ctx.fill();
    
    if (currentPoint) {
      ctx.beginPath();
      ctx.arc(end.x, end.y, 6, 0, Math.PI * 2);
      ctx.fill();
      
      // Show distance
      const dx = end.x - startPoint.x;
      const dy = end.y - startPoint.y;
      const distance = Math.round(Math.sqrt(dx * dx + dy * dy));
      
      const midX = (startPoint.x + end.x) / 2;
      const midY = (startPoint.y + end.y) / 2;
      
      const text = `${distance}px`;
      ctx.font = 'bold 14px "Segoe UI", sans-serif';
      const metrics = ctx.measureText(text);
      
      // Background
      ctx.fillStyle = 'rgba(0, 0, 0, 0.85)';
      ctx.fillRect(midX - metrics.width / 2 - 8, midY - 12, metrics.width + 16, 24);
      
      // Text
      ctx.fillStyle = 'white';
      ctx.fillText(text, midX - metrics.width / 2, midY + 5);
    }
  }
}


