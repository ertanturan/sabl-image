import sys

from PySide6.QtWidgets import QApplication, QLabel, QMainWindow


def create_window() -> QMainWindow:
    window = QMainWindow()
    window.setWindowTitle("Simple Images")
    window.resize(960, 640)
    window.setCentralWidget(QLabel("Simple Images is being prepared."))
    return window


def main() -> int:
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("Simple Images")
    window = create_window()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
