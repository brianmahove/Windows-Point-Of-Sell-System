
# import sys
# from PyQt6.QtWidgets import QApplication
# from pos_app.gui.login_window import LoginWindow

# def main():
#     """Main application entry point."""
#     app = QApplication(sys.argv)
#     login_window = LoginWindow()
#     login_window.show()

#     sys.exit(app.exec())

# if __name__ == '__main__':
#     main()

import sys
from PyQt6.QtWidgets import QApplication
from pos_app.gui.login_window import LoginWindow
from pos_app.gui.main_window import POSMainWindow

def main():
    """Main application entry point."""
    app = QApplication(sys.argv)

    # TEMPORARY: Skip login and open main window directly
    main_window = POSMainWindow()
    main_window.show()

    # If you want to test login later, comment out the above lines and uncomment below:
    # login_window = LoginWindow()
    # login_window.show()

    sys.exit(app.exec())

if __name__ == '__main__':
    main()
