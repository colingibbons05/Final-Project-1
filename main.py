"""
main.py

Runs the application.
"""

from logic import *

def main() -> None:
    """Start the application."""
    application = QtWidgets.QApplication([])
    window = Logic()
    window.show()
    application.exec()


if __name__ == "__main__":
    main()
