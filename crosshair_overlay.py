from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QApplication, QPushButton, QHBoxLayout, QMainWindow, QDialog, QDialogButtonBox, QCheckBox, QSlider, QLineEdit
from PyQt5.QtCore import Qt, QPoint, pyqtSignal, QTimer, QObject, QEvent
from PyQt5.QtGui import QPainter, QPen, QColor, QCursor, QFont, QLinearGradient, QIntValidator
import sys
try:
    from pynput import mouse
    PYNPUT_AVAILABLE = True
except ImportError:
    PYNPUT_AVAILABLE = False


class ColorStripPicker(QWidget):
    """Minimal horizontal hue gradient picker emitting QColor on selection.
    Preview brightness can be higher than emitted alpha for better visibility in UI.
    """

    color_changed = pyqtSignal(QColor)

    def __init__(self, alpha=128, preview_alpha=230, parent=None):
        super().__init__(parent)
        self.setFixedHeight(18)
        self._emit_alpha = alpha
        self._preview_alpha = preview_alpha
        self._hue = 0  # 0..359
        self.setCursor(Qt.PointingHandCursor)

    def paintEvent(self, event):
        painter = QPainter(self)
        grad = QLinearGradient(0, 0, self.width(), 0)
        # Color stops across hue wheel
        stops = [0, 60, 120, 180, 240, 300, 360]
        for h in stops:
            grad.setColorAt(h / 360.0, QColor.fromHsv(h % 360, 255, 255, self._preview_alpha))
        painter.fillRect(self.rect(), grad)
        # Draw a simple border
        painter.setPen(QColor(85, 85, 85))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))

    def _update_from_x(self, x):
        x = max(0, min(x, max(1, self.width()) - 1))
        ratio = x / max(1, self.width() - 1)
        self._hue = int(round(ratio * 359))
        color = QColor.fromHsv(self._hue, 255, 255, self._emit_alpha)
        self.color_changed.emit(color)
        self.update()

    def mousePressEvent(self, event):
        if event.buttons() & Qt.LeftButton:
            self._update_from_x(event.x())

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton:
            self._update_from_x(event.x())


class ControlPanel(QWidget):
    """A draggable control panel for the crosshair overlay."""
    
    toggle_signal = pyqtSignal(bool)
    toggle_grid_signal = pyqtSignal(bool)
    grid_color_signal = pyqtSignal(QColor)
    grid_spacing_signal = pyqtSignal(int)
    measure_toggle_signal = pyqtSignal(bool)
    clear_measure_signal = pyqtSignal()
    toggle_mode_signal = pyqtSignal(bool)  # True = raw (physical) pixels
    select_monitors_signal = pyqtSignal()
    exit_signal = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Set up window properties - make it a separate window
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        
        # Make panel wider for readability and let height fit contents
        self.setMinimumWidth(260)
        
        # Set a solid background
        self.setStyleSheet("background-color: rgba(30, 30, 30, 200);")
        
        # Create layout
        layout = QVBoxLayout()
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)
        
        # Header with collapse button and title
        self.title_label = QLabel("Crosshair Controls")
        self.title_label.setStyleSheet("color: white; font-weight: bold;")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.collapse_button = QPushButton("-")
        self.collapse_button.setFixedSize(22, 22)
        self.collapse_button.setStyleSheet("""
            QPushButton { background-color: rgba(60, 60, 60, 200); color:white; border:1px solid #555; border-radius:3px; padding:0; }
            QPushButton:hover { background-color: rgba(80, 80, 80, 200); }
        """)
        header_row = QHBoxLayout()
        header_row.addWidget(self.collapse_button, 0)
        header_row.addWidget(self.title_label, 1)
        layout.addLayout(header_row)
        
        # Button layout
        button_layout = QHBoxLayout()
        
        # Toggle crosshair button
        self.toggle_button = QPushButton("Hide Crosshair")
        self.toggle_button.setCheckable(True)
        self.toggle_button.setMinimumWidth(130)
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
        self.toggle_grid_button.setMinimumWidth(130)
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
        # Gradient color picker sized to Exit button width (brighter preview)
        self.grid_color_picker = ColorStripPicker(alpha=128, preview_alpha=245)
        
        # Coordinate mode toggle (Raw vs Logical)
        self.toggle_mode_button = QPushButton("Raw Pixels")
        self.toggle_mode_button.setCheckable(True)
        self.toggle_mode_button.setChecked(True)
        self.toggle_mode_button.setMinimumWidth(130)
        # Monitors select button
        self.select_monitors_button = QPushButton("Monitors…")
        self.select_monitors_button.setMinimumWidth(100)
        # Settings button (small gear), will be placed left of Hide Grid
        self.settings_button = QPushButton("⚙")
        self.settings_button.setFixedSize(22, 22)
        self.settings_button.setStyleSheet("""
            QPushButton {
                background-color: rgba(60, 60, 60, 200);
                color: white;
                border: 1px solid #555;
                border-radius: 3px;
                padding: 0px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(80, 80, 80, 200); }
        """)
        self.select_monitors_button.setStyleSheet("""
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
        """)
        self.toggle_mode_button.setStyleSheet("""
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
        self.exit_button.setMinimumWidth(70)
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
        layout.addLayout(button_layout)
        # Row with Hide Grid and color strip (strip width matches Exit)
        grid_row = QHBoxLayout()
        grid_row.addWidget(self.settings_button, 0)
        grid_row.addWidget(self.toggle_grid_button, 1)
        picker_width = self.exit_button.sizeHint().width()
        self.grid_color_picker.setFixedWidth(picker_width)
        grid_row.addWidget(self.grid_color_picker, 0)
        layout.addLayout(grid_row)
        # Measurement controls under the gradient
        measure_row = QHBoxLayout()
        self.measure_toggle_button = QPushButton("Measure")
        self.measure_toggle_button.setCheckable(True)
        self.measure_toggle_button.setFixedHeight(22)
        self.measure_toggle_button.setStyleSheet("""
            QPushButton { background-color: rgba(60,60,60,200); color:white; border:1px solid #555; border-radius:3px; padding:2px 6px; }
            QPushButton:hover { background-color: rgba(80,80,80,200); }
            QPushButton:checked { background-color: rgba(100,100,100,200); }
        """)
        self.clear_measure_button = QPushButton("Clear")
        self.clear_measure_button.setFixedHeight(22)
        self.clear_measure_button.setStyleSheet("""
            QPushButton { background-color: rgba(60,60,60,200); color:white; border:1px solid #555; border-radius:3px; padding:2px 6px; }
            QPushButton:hover { background-color: rgba(80,80,80,200); }
        """)
        measure_row.addWidget(self.measure_toggle_button, 1)
        measure_row.addWidget(self.clear_measure_button, 0)
        layout.addLayout(measure_row)
        # Row with Raw Pixels toggle and Monitors button
        mode_row = QHBoxLayout()
        mode_row.addWidget(self.toggle_mode_button, 1)
        mode_row.addWidget(self.select_monitors_button, 0)
        layout.addLayout(mode_row)
        self.setLayout(layout)
        
        # Connect buttons to signals
        self.toggle_button.clicked.connect(self.toggle_crosshair)
        self.toggle_grid_button.clicked.connect(self.toggle_grid)
        self.toggle_mode_button.clicked.connect(self.toggle_mode)
        self.grid_color_picker.color_changed.connect(self.grid_color_signal.emit)
        self.exit_button.clicked.connect(self.exit_app)
        self.select_monitors_button.clicked.connect(self._emit_select_monitors)
        self.settings_button.clicked.connect(self.open_settings)
        self.measure_toggle_button.clicked.connect(lambda checked: self.measure_toggle_signal.emit(checked))
        self.clear_measure_button.clicked.connect(self.clear_measure_signal.emit)
        self.collapse_button.clicked.connect(self._toggle_collapse)
        
        # Dragging functionality
        self.dragging = False
        self.offset = QPoint()
        # Collapse state tracking
        self._is_collapsed = False
        self._content_widgets = [self.title_label, self.toggle_button, self.exit_button, self.toggle_grid_button, self.grid_color_picker,
                                 self.measure_toggle_button, self.clear_measure_button, self.toggle_mode_button,
                                 self.select_monitors_button, self.settings_button]

    def _toggle_collapse(self):
        self._is_collapsed = not self._is_collapsed
        for w in self._content_widgets:
            # keep the collapse button visible; hide others
            if w is not self.collapse_button:
                w.setVisible(not self._is_collapsed)
        if self._is_collapsed:
            self.collapse_button.setText("+")
            self.setFixedSize(self.collapse_button.width() + 16, self.collapse_button.height() + 16)
        else:
            self.collapse_button.setText("-")
            self.setFixedSize(self.sizeHint())
    
    def toggle_crosshair(self):
        self.toggle_signal.emit(self.toggle_button.isChecked())
    
    def toggle_grid(self):
        self.toggle_grid_signal.emit(self.toggle_grid_button.isChecked())
    
    def toggle_mode(self):
        # True when checked -> Raw Pixels
        is_raw = self.toggle_mode_button.isChecked()
        self.toggle_mode_button.setText("Raw Pixels" if is_raw else "Logical Coords")
        self.toggle_mode_signal.emit(is_raw)
    
    def _emit_select_monitors(self):
        self.select_monitors_signal.emit()
    
    def open_settings(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Settings")
        # High-contrast dark theme for dialog
        dialog.setStyleSheet("""
            QDialog { background-color: #1e1e1e; }
            QLabel { color: #ffffff; }
            QLineEdit { background: #2b2b2b; color: #ffffff; border: 1px solid #555; border-radius: 3px; padding: 4px; }
            QSlider::groove:horizontal { height: 6px; background: #444; border-radius: 3px; }
            QSlider::handle:horizontal { width: 12px; background: #3296ff; margin: -6px 0; border-radius: 6px; }
            QPushButton { background-color: #333; color: #fff; border: 1px solid #555; border-radius: 3px; padding: 6px 10px; }
            QPushButton:hover { background-color: #444; }
        """)
        v = QVBoxLayout(dialog)
        label = QLabel("Grid spacing (pixels)")
        v.addWidget(label)
        slider = QSlider(Qt.Horizontal)
        slider.setMinimum(1)
        slider.setMaximum(1000)
        slider.setSingleStep(1)
        # use current spacing if provided
        current = getattr(self, 'current_grid_spacing', 100)
        slider.setValue(int(current))
        v.addWidget(slider)
        input_row = QHBoxLayout()
        input_label = QLabel("Value:")
        input_row.addWidget(input_label)
        input_edit = QLineEdit(str(current))
        input_edit.setValidator(QIntValidator(1, 1000, self))
        input_edit.setFixedWidth(80)
        input_row.addWidget(input_edit)
        input_row.addStretch(1)
        v.addLayout(input_row)
        # Sync slider and edit
        slider.valueChanged.connect(lambda val: input_edit.setText(str(val)))
        def on_text_changed(text):
            if text.isdigit():
                val = max(1, min(1000, int(text)))
                slider.setValue(val)
        input_edit.textChanged.connect(on_text_changed)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        v.addWidget(buttons)
        def accept():
            self.grid_spacing_signal.emit(slider.value())
            # remember for next open
            self.current_grid_spacing = slider.value()
            dialog.accept()
        buttons.accepted.connect(accept)
        buttons.rejected.connect(dialog.reject)
        dialog.exec_()
    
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


class MeasurementCaptureOverlay(QObject):
    """Global mouse listener for measurement mode using pynput."""
    measurement_complete = pyqtSignal(QPoint, QPoint)  # emits start and end points
    
    def __init__(self):
        super().__init__()
        self.anchor = None
        self.preview_end = None
        self.mouse_listener = None
        self.is_measuring = False
        
        # Visual overlay widget (just for darkening and preview)
        self.visual = QWidget(None)
        self.visual.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.visual.setAttribute(Qt.WA_TranslucentBackground)
        self.visual.setAttribute(Qt.WA_TransparentForMouseEvents)  # Don't capture - pynput does
        self.visual.setStyleSheet("background:rgba(0,0,0,100);")
        # Cover all screens
        screens = QApplication.screens()
        if screens:
            rect = screens[0].geometry()
            for s in screens[1:]:
                rect = rect.united(s.geometry())
            self.visual.setGeometry(rect)
        # Timer for live preview painting
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.visual.update)
        self.timer.start(16)
        # Override visual's paintEvent
        self.visual.paintEvent = self._paint_preview

    def _on_click(self, x, y, button, pressed):
        """pynput mouse click callback"""
        if not pressed or button != mouse.Button.left:
            return
        if not self.is_measuring:
            return
        
        pos = QPoint(int(x), int(y))
        if self.anchor is None:
            self.anchor = QPoint(pos.x(), pos.y())
            print(f"[MEASURE] First click at {self.anchor}")
            self.visual.update()
        else:
            # Second click completes measurement
            end = QPoint(pos.x(), pos.y())
            print(f"[MEASURE] Second click: {self.anchor} -> {end}")
            self._complete_measurement(self.anchor, end)
    
    def _on_move(self, x, y):
        """pynput mouse move callback"""
        if self.is_measuring and self.anchor is not None:
            self.preview_end = QPoint(int(x), int(y))
    
    def _complete_measurement(self, start, end):
        print(f"[MEASURE] Completing: {start} -> {end}")
        self.measurement_complete.emit(start, end)
        self.stop_measurement()
    
    def _paint_preview(self, event):
        """Custom paint for visual overlay"""
        painter = QPainter(self.visual)
        # Draw magenta test square
        painter.fillRect(10, 10, 100, 100, QColor(255, 0, 255, 150))
        if self.anchor is not None:
            pen = QPen(QColor(255, 220, 50, 255))
            pen.setWidth(4)
            painter.setPen(pen)
            end = self.preview_end if self.preview_end else self.anchor
            painter.drawLine(self.anchor, end)
            # Draw circles at endpoints
            painter.setBrush(QColor(255, 220, 50, 255))
            painter.drawEllipse(self.anchor, 8, 8)
            if self.preview_end:
                painter.drawEllipse(self.preview_end, 8, 8)

    def start_measurement(self):
        if not PYNPUT_AVAILABLE:
            print("[MEASURE] pynput not available, measurement disabled")
            return
        
        self.anchor = None
        self.preview_end = None
        self.is_measuring = True
        
        # Show visual overlay
        screens = QApplication.screens()
        if screens:
            rect = screens[0].geometry()
            for s in screens[1:]:
                rect = rect.united(s.geometry())
            self.visual.setGeometry(rect)
        self.visual.show()
        self.visual.raise_()
        QApplication.setOverrideCursor(Qt.CrossCursor)
        
        # Start global mouse listener
        self.mouse_listener = mouse.Listener(
            on_click=self._on_click,
            on_move=self._on_move
        )
        self.mouse_listener.start()
        print(f"[MEASURE] Started global mouse listener")
    
    def stop_measurement(self):
        self.is_measuring = False
        self.visual.hide()
        QApplication.restoreOverrideCursor()
        if self.mouse_listener:
            self.mouse_listener.stop()
            self.mouse_listener = None
        self.anchor = None
        self.preview_end = None
        print(f"[MEASURE] Stopped measurement")


class CrosshairWidget(QWidget):
    """Ultra-minimalist widget with just horizontal and vertical lines."""
    
    def __init__(self):
        super().__init__(None)
        
        # Coordinate mode: True -> raw (physical) pixels, False -> logical (scaled) pixels
        self.use_raw_pixels = True
        # Crosshair color (default red)
        self.crosshair_color = QColor(255, 0, 0, 255)
        # Track current screen to avoid changing geometry during paint
        self.current_screen = QApplication.primaryScreen()
        # Measurement segments (drawn but not interactive here)
        self.measure_segments = []  # list[tuple[QPoint, QPoint]] in global coords
        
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
        
        # The timer updates the position and screen affinity
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.on_tick)
        self.timer.start(16)  # ~60 fps
    
    def set_use_raw_pixels(self, use_raw_pixels):
        self.use_raw_pixels = bool(use_raw_pixels)
        # Force repaint so label updates immediately
        self.repaint()

    def set_crosshair_color(self, color: QColor):
        # Use full opacity for crosshair for visibility
        new_color = QColor(color)
        new_color.setAlpha(255)
        self.crosshair_color = new_color
        self.repaint()

    def add_measurement_segment(self, start_global: QPoint, end_global: QPoint):
        # Store segments in global coordinates
        self.measure_segments.append((QPoint(start_global.x(), start_global.y()), QPoint(end_global.x(), end_global.y())))
        self.update()

    def clear_measurements(self):
        self.measure_segments = []
        self.update()

    def on_tick(self):
        # Move overlay to the screen under cursor outside paintEvent to avoid recursion
        cursor_pos = QCursor.pos()
        screen = QApplication.screenAt(cursor_pos) or QApplication.primaryScreen()
        if screen is not None:
            if self.current_screen != screen:
                self.current_screen = screen
            geo = screen.geometry()
            if self.geometry() != geo:
                self.setGeometry(geo)
        self.update()

    def paintEvent(self, event):
        # Get painter object with antialiasing
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Get current cursor position
        cursor_pos = QCursor.pos()
        # Use current tracked screen and widget geometry
        screen = self.current_screen or QApplication.primaryScreen()
        geo = self.geometry() if not self.geometry().isNull() else (screen.geometry() if screen else QApplication.primaryScreen().geometry())
        # Cursor position relative to this screen (widget-local coordinates)
        local_x = cursor_pos.x() - geo.x()
        local_y = cursor_pos.y() - geo.y()
        
        # Draw crosshair with thin red pen
        pen = QPen(self.crosshair_color)
        pen.setWidth(1)
        painter.setPen(pen)
        
        # Draw the horizontal line
        painter.drawLine(0, local_y, self.width(), local_y)
        
        # Draw the vertical line
        painter.drawLine(local_x, 0, local_x, self.height())
        
        # Calculate coordinates (with top-left origin)
        if self.use_raw_pixels:
            # Convert to physical pixels using per-screen devicePixelRatio
            dpr = getattr(screen, 'devicePixelRatio', lambda: 1.0)() if screen else 1.0
            # Logical coords within this screen (clamped to avoid overshoot)
            local_logical_x = max(0, min(local_x, geo.width() - 1))
            local_logical_y = max(0, min(local_y, geo.height() - 1))
            # Physical dimensions (rounded) and mapped raw pixels
            phys_w = int(round(geo.width() * dpr))
            phys_h = int(round(geo.height() * dpr))
            raw_x = int(round(local_logical_x * dpr))
            raw_y = int(round(local_logical_y * dpr))
            # Clamp to [0, max]
            top_left_x = max(0, min(raw_x, phys_w - 1))
            top_left_y = max(0, min(raw_y, phys_h - 1))
        else:
            # Logical (scaled) coordinates relative to current monitor
            top_left_x = max(0, min(local_x, geo.width() - 1))
            top_left_y = max(0, min(local_y, geo.height() - 1))
        
        # Set up font for coordinates
        font = QFont()
        font.setPointSize(11)
        font.setBold(True)
        painter.setFont(font)
        
        # Create a solid black background rectangle for coordinates
        # Measure text and add padding
        metrics = painter.fontMetrics()
        coords_text = f"X: {top_left_x}, Y: {top_left_y}{' (raw)' if self.use_raw_pixels else ''}"
        text_width = metrics.horizontalAdvance(coords_text)
        text_height = metrics.height()
        padding_x = 8
        padding_y = 6
        rect_width = text_width + padding_x * 2
        rect_height = text_height + padding_y
        rect_x = local_x + 10
        rect_y = local_y + 10
        
        # Adjust if too close to edges
        if rect_x + rect_width > self.width():
            rect_x = local_x - rect_width - 10
        if rect_y + rect_height > self.height():
            rect_y = local_y - rect_height - 10
            
        # Draw subtle drop shadow then the rectangle for readability
        painter.fillRect(rect_x + 1, rect_y + 1, rect_width, rect_height, QColor(0, 0, 0, 160))
        painter.fillRect(rect_x, rect_y, rect_width, rect_height, QColor(0, 0, 0, 220))
        
        # Display the coordinates in white text
        painter.setPen(QColor(255, 255, 255))
        baseline = rect_y + rect_height - padding_y // 2
        painter.drawText(rect_x + padding_x, baseline, coords_text)

        # Draw measurement segments (yellow) and distances in widget-local coords
        if self.measure_segments:
            print(f"[PAINT] Drawing {len(self.measure_segments)} segments, geo offset: ({geo.x()}, {geo.y()})")
            seg_pen = QPen(QColor(255, 220, 50, 255))
            seg_pen.setWidth(4)
            painter.setPen(seg_pen)
            for idx, (a_global, b_global) in enumerate(self.measure_segments):
                # Convert global coords to widget-local
                a = QPoint(a_global.x() - geo.x(), a_global.y() - geo.y())
                b = QPoint(b_global.x() - geo.x(), b_global.y() - geo.y())
                print(f"[PAINT] Segment {idx}: global ({a_global.x()},{a_global.y()}) -> ({b_global.x()},{b_global.y()}), local ({a.x()},{a.y()}) -> ({b.x()},{b.y()})")
                painter.drawLine(a, b)
                # Draw endpoint circles for visibility
                painter.setBrush(QColor(255, 220, 50, 255))
                painter.drawEllipse(a, 6, 6)
                painter.drawEllipse(b, 6, 6)
                dx = b_global.x() - a_global.x()
                dy = b_global.y() - a_global.y()
                if self.use_raw_pixels:
                    dpr = getattr(self.current_screen, 'devicePixelRatio', lambda: 1.0)() if self.current_screen else 1.0
                    dist = int(round((dx * dx + dy * dy) ** 0.5 * dpr))
                else:
                    dist = int(round((dx * dx + dy * dy) ** 0.5))
                mid_x = (a.x() + b.x()) // 2
                mid_y = (a.y() + b.y()) // 2
                text = f"{dist}px"
                tw = metrics.horizontalAdvance(text)
                th = metrics.height()
                bx = mid_x - tw // 2 - 6
                by = mid_y - th // 2 - 4
                painter.fillRect(bx + 1, by + 1, tw + 12, th + 8, QColor(0, 0, 0, 160))
                painter.fillRect(bx, by, tw + 12, th + 8, QColor(0, 0, 0, 220))
                painter.setPen(QColor(255, 255, 255))
                painter.drawText(bx + 6, by + th + 2, text)


class GridWidget(QWidget):
    """A widget displaying a static grid of red lines across the entire screen."""
    
    def __init__(self, screen_geo=None):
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
        self.screen = screen_geo or QApplication.primaryScreen().geometry()
        # Cover the target screen
        self.setGeometry(self.screen)
        
        # Grid spacing (in pixels)
        self.grid_spacing = 100
        self.grid_color = QColor(255, 0, 0, 128)
    
    def paintEvent(self, event):
        # Get painter object
        painter = QPainter(self)
        
        # Create a semi-transparent pen for the grid
        pen = QPen(self.grid_color)
        pen.setWidth(1)
        painter.setPen(pen)
        
        # Draw vertical grid lines
        for x in range(0, self.width(), self.grid_spacing):
            painter.drawLine(x, 0, x, self.height())
        
        # Draw horizontal grid lines
        for y in range(0, self.height(), self.grid_spacing):
            painter.drawLine(0, y, self.width(), y)
    def set_grid_color(self, color: QColor):
        self.grid_color = color
        self.repaint()
    def set_grid_spacing(self, spacing: int):
        self.grid_spacing = max(1, int(spacing))
        self.repaint()

class CrosshairOverlay(QObject):
    """Main application controller."""
    
    def __init__(self):
        super().__init__()
        
        # Create widgets as independent windows
        self.crosshair = CrosshairWidget()
        self.measurement_overlay = MeasurementCaptureOverlay()
        # Manage multiple grid overlays keyed by screen name
        self.grids = {}
        self.last_grid_color = QColor(255, 0, 0, 128)
        self.control_panel = ControlPanel()
        
        # Position the control panel
        self.control_panel.move(20, 20)
        
        # Connect signals
        self.control_panel.toggle_signal.connect(self.toggle_crosshair)
        self.control_panel.toggle_grid_signal.connect(self.toggle_grid)
        self.control_panel.grid_color_signal.connect(self.set_all_grids_color)
        self.control_panel.grid_color_signal.connect(self.crosshair.set_crosshair_color)
        self.control_panel.toggle_mode_signal.connect(self.set_coordinate_mode)
        self.control_panel.select_monitors_signal.connect(self.open_monitors_dialog)
        self.control_panel.measure_toggle_signal.connect(self.on_measure_toggle)
        self.control_panel.clear_measure_signal.connect(self.crosshair.clear_measurements)
        self.control_panel.grid_spacing_signal.connect(self.set_all_grids_spacing)
        self.control_panel.exit_signal.connect(self.quit_application)
        # When measurement completes, add segment to crosshair and sync UI
        self.measurement_overlay.measurement_complete.connect(self.on_measurement_complete)
        
        # Show the windows
        self.crosshair.show()
        # Default: show grid on primary screen
        primary = QApplication.primaryScreen()
        if primary is not None:
            name = primary.name()
            grid = GridWidget(screen_geo=primary.geometry())
            grid.set_grid_color(self.last_grid_color)
            self.grids[name] = grid
            grid.show()
        self.control_panel.show()
        
        # Install global event filter for keyboard shortcuts
        QApplication.instance().installEventFilter(self)
    
    def on_measure_toggle(self, enabled: bool):
        if enabled:
            self.measurement_overlay.start_measurement()
        else:
            self.measurement_overlay.stop_measurement()

    def on_measurement_complete(self, start: QPoint, end: QPoint):
        print(f"[OVERLAY] Received measurement: {start} -> {end}")
        # Add segment to crosshair in global coords
        self.crosshair.add_measurement_segment(start, end)
        print(f"[OVERLAY] Crosshair now has {len(self.crosshair.measure_segments)} segments")
        # Force multiple repaints to ensure visibility
        self.crosshair.repaint()
        self.crosshair.update()
        self.crosshair.raise_()
        # Turn off the toggle
        self.control_panel.measure_toggle_button.setChecked(False)

    def set_coordinate_mode(self, is_raw):
        # Update crosshair widget coordinate mode
        self.crosshair.set_use_raw_pixels(is_raw)
    
    def toggle_crosshair(self, hidden):
        if hidden:
            self.crosshair.hide()
        else:
            self.crosshair.show()
        self.control_panel.toggle_button.setText("Show Crosshair" if hidden else "Hide Crosshair")
    
    def toggle_grid(self, hidden):
        for grid in self.grids.values():
            if hidden:
                grid.hide()
            else:
                grid.show()
        self.control_panel.toggle_grid_button.setText("Show Grid" if hidden else "Hide Grid")
    
    def quit_application(self):
        self.crosshair.close()
        for grid in self.grids.values():
            grid.close()
        self.control_panel.close()
        QApplication.instance().quit()
    
    def eventFilter(self, obj, event):
        # Global event filter for keyboard shortcuts
        if event.type() == QEvent.KeyPress:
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

    def set_all_grids_color(self, color: QColor):
        self.last_grid_color = QColor(color)
        for grid in self.grids.values():
            grid.set_grid_color(self.last_grid_color)
    def set_all_grids_spacing(self, spacing: int):
        for grid in self.grids.values():
            grid.set_grid_spacing(spacing)

    def open_monitors_dialog(self):
        dialog = QDialog(self.control_panel)
        dialog.setWindowTitle("Select Monitors")
        dialog.setStyleSheet("""
            QDialog { background-color: #1e1e1e; }
            QLabel, QCheckBox { color: #ffffff; }
            QPushButton { background-color: #333; color: #fff; border: 1px solid #555; border-radius: 3px; padding: 6px 10px; }
            QPushButton:hover { background-color: #444; }
        """)
        vbox = QVBoxLayout(dialog)
        checkboxes = []
        for screen in QApplication.screens():
            label = f"{screen.name()} – {screen.geometry().width()}×{screen.geometry().height()}"
            cb = QCheckBox(label)
            cb.setChecked(screen.name() in self.grids)
            cb._screen = screen
            vbox.addWidget(cb)
            checkboxes.append(cb)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        vbox.addWidget(buttons)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        if dialog.exec_() == QDialog.Accepted:
            selected = {cb._screen.name(): cb._screen for cb in checkboxes if cb.isChecked()}
            # Close deselected grids
            for name, grid in list(self.grids.items()):
                if name not in selected:
                    grid.close()
                    del self.grids[name]
            # Open newly selected grids
            for name, screen in selected.items():
                if name not in self.grids:
                    grid = GridWidget(screen_geo=screen.geometry())
                    grid.set_grid_color(self.last_grid_color)
                    self.grids[name] = grid
                    # Respect current visibility state of toggle
                    if self.control_panel.toggle_grid_button.isChecked():
                        grid.hide()
                    else:
                        grid.show()