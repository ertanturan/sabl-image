import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from sabl_images.ui.window import MainWindow


def main() -> int:
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("Simple Images")
    app.setOrganizationName("SABL")
    window = MainWindow()
    window.show()
    if len(sys.argv) > 1:
        window.request_image(Path(sys.argv[1]))
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
