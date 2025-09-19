import sys
from PySide6 import QtWidgets
from lane_detection.gui import Application

def main():
    app = QtWidgets.QApplication(sys.argv)
    if sys.platform == "win32":
        app.setStyle("Fusion")
    widget = Application("assets/drivingPWP.mp4")
    widget.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
