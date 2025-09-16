# from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QPushButton, QLabel, QMessageBox
# from PyQt6.QtCore import pyqtSignal
# from pos_app.services.db_manager import DBManager
# from pos_app.gui.main_window import POSMainWindow

# class LoginWindow(QWidget):
#     """A login window for user authentication."""
    
#     login_successful = pyqtSignal()

#     def __init__(self):
#         super().__init__()
#         # Correctly pass parameters to DBManager
#         self.db_manager = DBManager(
#             host="localhost",
#             user="root", # Replace with your MySQL username
#             password="123456", # Use the password you set during installation
#             database="pos_db"
#         )
#         self.init_ui()

#     def init_ui(self):
#         """Initializes the user interface elements."""
#         self.setWindowTitle("POS Login")
#         self.setFixedSize(300, 150)

#         layout = QVBoxLayout()
#         self.username_input = QLineEdit()
#         self.username_input.setPlaceholderText("Username")
#         self.password_input = QLineEdit()
#         self.password_input.setPlaceholderText("Password")
#         self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

#         login_button = QPushButton("Login")
#         login_button.clicked.connect(self.check_login)

#         layout.addWidget(QLabel("Please Log In"))
#         layout.addWidget(self.username_input)
#         layout.addWidget(self.password_input)
#         layout.addWidget(login_button)
#         self.setLayout(layout)
        
#     def check_login(self):
#         """Authenticates the user against the local database."""
#         username = self.username_input.text()
#         password = self.password_input.text()

#         try:
#             if self.db_manager.connect():
#                 user = self.db_manager.get_user(username)
                
#                 # --- SIMPLE PASSWORD CHECK FOR DEMO ONLY ---
#                 if user and password == "admin": 
#                     QMessageBox.information(self, "Success", "Login successful!")
#                     self.open_main_window()
#                 else:
#                     QMessageBox.warning(self, "Error", "Invalid username or password.")
                    
                
#                 self.db_manager.close()
#             else:
#                 QMessageBox.critical(self, "Database Error", "Could not connect to the database. Check your credentials.")
           

#         except Exception as e:
#             QMessageBox.critical(self, "Fatal Error", f"An unexpected error occurred: {e}")
          

   

#     def open_main_window(self):
#         """Opens the main POS window and closes the login window."""
#         self.main_window = POSMainWindow()
#         self.main_window.show()
#         self.close()

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QPushButton, QLabel, QMessageBox
from PyQt6.QtCore import pyqtSignal
from pos_app.services.db_manager import DBManager
from pos_app.gui.main_window import POSMainWindow

class LoginWindow(QWidget):
    """A login window for user authentication."""
    
    login_successful = pyqtSignal()

    def __init__(self):
        super().__init__()
        print("[DEBUG] Initializing LoginWindow...")
        
        # Correctly pass parameters to DBManager
        self.db_manager = DBManager(
            host="localhost",
            user="root", # Replace with your MySQL username
            password="123456", # Use the password you set during installation
            database="pos_db"
        )
        print(f"[DEBUG] DBManager initialized with host={self.db_manager.host}, user={self.db_manager.user}")
        
        self.init_ui()

    def init_ui(self):
        """Initializes the user interface elements."""
        print("[DEBUG] Setting up UI...")
        self.setWindowTitle("POS Login")
        self.setFixedSize(300, 150)

        layout = QVBoxLayout()
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        login_button = QPushButton("Login")
        login_button.clicked.connect(self.check_login)

        layout.addWidget(QLabel("Please Log In"))
        layout.addWidget(self.username_input)
        layout.addWidget(self.password_input)
        layout.addWidget(login_button)
        self.setLayout(layout)
        print("[DEBUG] UI setup complete.")

    def check_login(self):
        """Authenticates the user against the local database."""
        print("[DEBUG] Login button clicked.")
        username = self.username_input.text()
        password = self.password_input.text()
        print(f"[DEBUG] Entered username='{username}', password='{password}'")

        # --- TEMPORARY BYPASS FOR TESTING ---
        print("[DEBUG] Bypassing login, opening main window directly.")
        self.open_main_window()
        return

        # --- ORIGINAL LOGIN CODE (COMMENTED OUT) ---
        # try:
        #     if self.db_manager.connect():
        #         print("[DEBUG] Database connection successful.")
        #         user = self.db_manager.get_user(username)
        #         print(f"[DEBUG] User fetched from DB: {user}")
                
        #         if user and password == "admin": 
        #             print("[DEBUG] Login successful.")
        #             QMessageBox.information(self, "Success", "Login successful!")
        #             self.open_main_window()
        #         else:
        #             print("[DEBUG] Invalid username or password.")
        #             QMessageBox.warning(self, "Error", "Invalid username or password.")
                
        #         self.db_manager.close()
        #         print("[DEBUG] Database connection closed.")
        #     else:
        #         print("[DEBUG] Database connection failed.")
        #         QMessageBox.critical(self, "Database Error", "Could not connect to the database. Check your credentials.")

        # except Exception as e:
        #     print(f"[DEBUG] Exception occurred: {e}")
        #     QMessageBox.critical(self, "Fatal Error", f"An unexpected error occurred: {e}")

    

    def open_main_window(self):
        """Opens the main POS window and hides the login window."""
        print("[DEBUG] Opening main POS window...")
        self.main_window = POSMainWindow()  # Keep a reference!
        self.main_window.show()
        self.hide()  # Hide login window instead of closing it
        print("[DEBUG] LoginWindow hidden. POSMainWindow should now be visible.")

