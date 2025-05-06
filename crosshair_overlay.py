from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QApplication, QPushButton, QHBoxLayout, QMainWindow
from PyQt5.QtCore import Qt, QPoint, pyqtSignal, QTimer, QObject
from PyQt5.QtGui import QPainter, QPen, QColor, QCursor, QFont
import sys


class ControlPanel(QWidget):
    """A draggable control panel for the crosshair overlay."""
    
    toggle_signal = pyqtSignal(bool)
    toggle_grid_signal = pyqtSignal(bool)
    exit_signal = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Set up window properties - make it a separate window
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        
        # Set fixed size for the control panel
        self.setFixedSize(150, 120)
        
        # Set a solid background
        self.setStyleSheet("background-color: rgba(30, 30, 30, 200);")
        
        # Create layout
        layout = QVBoxLayout()
        
        # Title label
        title = QLabel("Crosshair Controls")
        title.setStyleSheet("color: white; font-weight: bold;")
        title.setAlignment(Qt.AlignCenter)
        
        # Button layout
        button_layout = QHBoxLayout()
        
        # Toggle crosshair button
        self.toggle_button = QPushButton("Hide Crosshair")
        self.toggle_button.setCheckable(True)
        self.toggle_button.setStyleSheet("""
            QPushButton {
                background-color: rgba(60, 60, 60, 200);
                color: white;
                border: 1px solid #555;
                border-radius: 3px;
                padding: 5px;
            }
            QPushButton:hover {
                background-color: rgba(80, 80, 80, 200);
            }
            QPushButton:checked {
                background-color: rgba(100, 100, 100, 200);
            }
        """)
        
        # Toggle grid button
        self.toggle_grid_button = QPushButton("Hide Grid")
        self.toggle_grid_button.setCheckable(True)
        self.toggle_grid_button.setStyleSheet("""
            QPushButton {
                background-color: rgba(60, 60, 60, 200);
                color: white;
                border: 1px solid #555;
                border-radius: 3px;
                padding: 5px;
            }
            QPushButton:hover {
                background-color: rgba(80, 80, 80, 200);
            }
            QPushButton:checked {
                background-color: rgba(100, 100, 100, 200);
            }
        """)
        
        # Exit button
        self.exit_button = QPushButton("Exit")
        self.exit_button.setStyleSheet("""
            QPushButton {
                background-color: rgba(120, 30, 30, 200);
                color: white;
                border: 1px solid #555;
                border-radius: 3px;
                padding: 5px;
            }
            QPushButton:hover {
                background-color: rgba(150, 40, 40, 200);
            }
        """)
        
        # Add buttons to layout
        button_layout.addWidget(self.toggle_button)
        button_layout.addWidget(self.exit_button)
        
        # Add everything to main layout
        layout.addWidget(title)
        layout.addLayout(button_layout)
        layout.addWidget(self.toggle_grid_button)
        self.setLayout(layout)
        
        # Connect buttons to signals
        self.toggle_button.clicked.connect(self.toggle_crosshair)
        self.toggle_grid_button.clicked.connect(self.toggle_grid)
        self.exit_button.clicked.connect(self.exit_app)
        
        # Dragging functionality
        self.dragging = False
        self.offset = QPoint()
    
    def toggle_crosshair(self):
        self.toggle_signal.emit(self.toggle_button.isChecked())
    
    def toggle_grid(self):
        self.toggle_grid_signal.emit(self.toggle_grid_button.isChecked())
    
    def exit_app(self):
        self.exit_signal.emit()
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.offset = event.pos()
    
    def mouseMoveEvent(self, event):
        if self.dragging and event.buttons() & Qt.LeftButton:
            self.move(self.pos() + event.pos() - self.offset)
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging = False

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.exit_signal.emit()


class CrosshairWidget(QWidget):
    """Ultra-minimalist widget with just horizontal and vertical lines."""
    
    def __init__(self):
        super().__init__(None)
        
        # Set up the most minimal window possible
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowTransparentForInput | Qt.Tool)
        
        # These are critical for click-through in PyQt5
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.setFocusPolicy(Qt.NoFocus)
        
        # Clear any background
        self.setStyleSheet("background:transparent;")
        
        # Get screen geometry
        self.screen = QApplication.primaryScreen().geometry()
        
        # Cover the entire screen
        self.setGeometry(self.screen)
        
        # The timer updates the position
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.repaint)
        self.timer.start(16)  # ~60 fps
    
    def paintEvent(self, event):
        # Get painter object with antialiasing
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Get current cursor position
        cursor_pos = QCursor.pos()
        
        # Draw crosshair with thin red pen
        pen = QPen(QColor(255, 0, 0))
        pen.setWidth(1)
        painter.setPen(pen)
        
        # Draw the horizontal line
        painter.drawLine(0, cursor_pos.y(), self.width(), cursor_pos.y())
        
        # Draw the vertical line
        painter.drawLine(cursor_pos.x(), 0, cursor_pos.x(), self.height())
        
        # Calculate coordinates (with top-left origin)
        top_left_x = cursor_pos.x()
        top_left_y = cursor_pos.y()
        
        # Set up font for coordinates
        font = QFont()
        font.setPointSize(10)
        font.setBold(True)
        painter.setFont(font)
        
        # Create a solid black background rectangle for coordinates
        rect_width = 150
        rect_height = 22
        rect_x = cursor_pos.x() + 10
        rect_y = cursor_pos.y() + 10
        
        # Adjust if too close to edges
        if rect_x + rect_width > self.width():
            rect_x = cursor_pos.x() - rect_width - 10
        if rect_y + rect_height > self.height():
            rect_y = cursor_pos.y() - rect_height - 10
            
        # Draw the rectangle with solid black background
        painter.fillRect(rect_x, rect_y, rect_width, rect_height, QColor(0, 0, 0, 255))
        
        # Display the coordinates in white text
        painter.setPen(QColor(255, 255, 255))
        coords_text = f"X: {top_left_x}, Y: {top_left_y}"
        painter.drawText(rect_x + 5, rect_y + 16, coords_text)


class GridWidget(QWidget):
    """A widget displaying a static grid of red lines across the entire screen."""
    
    def __init__(self):
        super().__init__(None)
        
        # Set up the same transparent, click-through window as the crosshair
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowTransparentForInput | Qt.Tool)
        
        # These are critical for click-through in PyQt5
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.setFocusPolicy(Qt.NoFocus)
        
        # Clear any background
        self.setStyleSheet("background:transparent;")
        
        # Get screen geometry
        self.screen = QApplication.primaryScreen().geometry()
        
        # Cover the entire screen
        self.setGeometry(self.screen)
        
        # Grid spacing (in pixels)
        self.grid_spacing = 100
    
    def paintEvent(self, event):
        # Get painter object
        painter = QPainter(self)
        
        # Create a semi-transparent red pen for the grid
        pen = QPen(QColor(255, 0, 0, 128))
        pen.setWidth(1)
        painter.setPen(pen)
        
        # Draw vertical grid lines
        for x in range(0, self.width(), self.grid_spacing):
            painter.drawLine(x, 0, x, self.height())
        
        # Draw horizontal grid lines
        for y in range(0, self.height(), self.grid_spacing):
            painter.drawLine(0, y, self.width(), y)


class CrosshairOverlay(QObject):
    """Main application controller."""
    
    def __init__(self):
        super().__init__()
        
        # Create widgets as independent windows
        self.crosshair = CrosshairWidget()
        self.grid = GridWidget()
        self.control_panel = ControlPanel()
        
        # Position the control panel
        self.control_panel.move(20, 20)
        
        # Connect signals
        self.control_panel.toggle_signal.connect(self.toggle_crosshair)
        self.control_panel.toggle_grid_signal.connect(self.toggle_grid)
        self.control_panel.exit_signal.connect(self.quit_application)
        
        # Show the windows
        self.crosshair.show()
        self.grid.show()
        self.control_panel.show()
        
        # Install global event filter for keyboard shortcuts
        QApplication.instance().installEventFilter(self)
    
    def toggle_crosshair(self, hidden):
        if hidden:
            self.crosshair.hide()
        else:
            self.crosshair.show()
        self.control_panel.toggle_button.setText("Show Crosshair" if hidden else "Hide Crosshair")
    
    def toggle_grid(self, hidden):
        if hidden:
            self.grid.hide()
        else:
            self.grid.show()
        self.control_panel.toggle_grid_button.setText("Show Grid" if hidden else "Hide Grid")
    
    def quit_application(self):
        self.crosshair.close()
        self.grid.close()
        self.control_panel.close()
        QApplication.instance().quit()
    
    def eventFilter(self, obj, event):
        # Global event filter for keyboard shortcuts
        if event.type() == event.KeyPress:
            # ESC key to exit
            if event.key() == Qt.Key_Escape:
                self.quit_application()
                return True
                
            # F10 key to toggle crosshair
            elif event.key() == Qt.Key_F10:
                current_state = self.control_panel.toggle_button.isChecked()
                self.control_panel.toggle_button.setChecked(not current_state)
                self.toggle_crosshair(not current_state)
                return True
            
            # F11 key to toggle grid
            elif event.key() == Qt.Key_F11:
                current_state = self.control_panel.toggle_grid_button.isChecked()
                self.control_panel.toggle_grid_button.setChecked(not current_state)
                self.toggle_grid(not current_state)
                return True
                
        return False  # Let other events pass through 