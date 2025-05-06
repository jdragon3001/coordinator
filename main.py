#!/usr/bin/env python3

import sys
from PyQt5.QtWidgets import QApplication
from crosshair_overlay import CrosshairOverlay

def main():
    # Create the application
    app = QApplication(sys.argv)
    
    # Create the crosshair overlay
    overlay = CrosshairOverlay()
    
    # Run the application
    sys.exit(app.exec_())

if __name__ == "__main__":
    main() 