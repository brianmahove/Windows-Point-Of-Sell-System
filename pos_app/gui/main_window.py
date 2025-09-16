from PyQt6.QtWidgets import QMainWindow, QTabWidget, QVBoxLayout, QWidget, QLabel, QLineEdit, QPushButton, QListWidget, QFormLayout, QTableWidget, QTableWidgetItem, QHBoxLayout, QMessageBox
from pos_app.services.db_manager import DBManager
from pos_app.services.mongo_sync import MongoSync
import json

class POSMainWindow(QMainWindow):
    """The main application window for the POS system."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Point of Sale System")
        self.setGeometry(100, 100, 800, 600)

        # Initialize the database managers with error handling
        try:
            self.db_manager = DBManager(
                host="localhost",
                user="root",
                password="123456",
                database="pos_db"
            )
            # You must replace the password in this connection string!
            self.mongo_sync = MongoSync(
                connection_string="mongodb+srv://mahovebrian_db_user:<db_password>@pos-cluster.48wyfzd.mongodb.net/?retryWrites=true&w=majority&appName=POS-Cluster",
                database_name="pos_cloud_db"
            )
            
            # Connect to the local database and check for success
            if not self.db_manager.connect():
                QMessageBox.critical(self, "Connection Error", "Failed to connect to MySQL database.")
                # If connection fails, close the window
                self.close()
                return

        except Exception as e:
            QMessageBox.critical(self, "Initialization Error", f"An unexpected error occurred during startup: {e}")
            self.close()
            return

        self.current_sale = {}
        self.init_ui()

    def init_ui(self):
        """Initializes the main window's UI with a tabbed layout."""
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.sales_tab = QWidget()
        self.inventory_tab = QWidget()

        self.tabs.addTab(self.sales_tab, "Sales")
        self.tabs.addTab(self.inventory_tab, "Inventory")
        
        self.setup_sales_tab()
        self.setup_inventory_tab()
        
    def setup_sales_tab(self):
        """Sets up the sales screen UI."""
        layout = QHBoxLayout()

        # Left side: Product search and list
        product_layout = QVBoxLayout()
        self.product_search_input = QLineEdit()
        self.product_search_input.setPlaceholderText("Search Product...")
        self.product_list_widget = QListWidget()
        
        self.product_list_widget.itemClicked.connect(self.add_product_to_sale)
        
        product_layout.addWidget(QLabel("Products"))
        product_layout.addWidget(self.product_search_input)
        product_layout.addWidget(self.product_list_widget)
        
        self.load_products()

        # Right side: Sale details
        sale_layout = QVBoxLayout()
        self.sale_table = QTableWidget()
        self.sale_table.setColumnCount(4)
        self.sale_table.setHorizontalHeaderLabels(["Item", "Price", "Qty", "Subtotal"])
        self.sale_table.horizontalHeader().setStretchLastSection(True)

        self.total_label = QLabel("Total: $0.00")
        process_sale_button = QPushButton("Process Sale")
        process_sale_button.clicked.connect(self.process_sale)

        sale_layout.addWidget(QLabel("Current Sale"))
        sale_layout.addWidget(self.sale_table)
        sale_layout.addWidget(self.total_label)
        sale_layout.addWidget(process_sale_button)

        layout.addLayout(product_layout, 1)
        layout.addLayout(sale_layout, 2)
        
        self.sales_tab.setLayout(layout)

    def setup_inventory_tab(self):
        """Sets up the inventory management UI."""
        layout = QVBoxLayout()
        
        product_form = QFormLayout()
        self.product_name_input = QLineEdit()
        self.product_price_input = QLineEdit()
        self.product_stock_input = QLineEdit()
        
        add_product_button = QPushButton("Add Product")
        add_product_button.clicked.connect(self.add_product)
        
        product_form.addRow("Name:", self.product_name_input)
        product_form.addRow("Price:", self.product_price_input)
        product_form.addRow("Stock:", self.product_stock_input)

        layout.addLayout(product_form)
        layout.addWidget(add_product_button)
        
        self.inventory_tab.setLayout(layout)

    def load_products(self):
        """Loads all products into the product list widget."""
        products = self.db_manager.get_all_products()
        self.product_list_widget.clear()
        for product in products:
            self.product_list_widget.addItem(f"{product['name']} - ${product['price']:.2f}")

    def add_product_to_sale(self, item):
        """Adds a selected product to the current sale."""
        product_name = item.text().split(' - ')[0]
        product = self.db_manager.get_product_by_name(product_name)

        if product:
            if product_name in self.current_sale:
                self.current_sale[product_name]['quantity'] += 1
            else:
                self.current_sale[product_name] = {
                    'name': product['name'],
                    'price': float(product['price']),
                    'quantity': 1,
                    'product_id': product['id']
                }
            self.update_sale_table()

    def update_sale_table(self):
        """Updates the sale table and total amount."""
        self.sale_table.setRowCount(0)
        total_amount = 0
        for i, (name, item_data) in enumerate(self.current_sale.items()):
            row_position = self.sale_table.rowCount()
            self.sale_table.insertRow(row_position)
            
            subtotal = item_data['price'] * item_data['quantity']
            total_amount += subtotal
            
            self.sale_table.setItem(row_position, 0, QTableWidgetItem(name))
            self.sale_table.setItem(row_position, 1, QTableWidgetItem(f"${item_data['price']:.2f}"))
            self.sale_table.setItem(row_position, 2, QTableWidgetItem(str(item_data['quantity'])))
            self.sale_table.setItem(row_position, 3, QTableWidgetItem(f"${subtotal:.2f}"))
            
        self.total_label.setText(f"Total: ${total_amount:.2f}")

    def process_sale(self):
        """Processes a sale, updates local inventory, and uploads to the cloud."""
        if not self.current_sale:
            QMessageBox.warning(self, "No Items", "Please add items to the sale.")
            return

        total_amount = sum(item['price'] * item['quantity'] for item in self.current_sale.values())
        
        # 1. Add sale to local MySQL database
        sale_items = list(self.current_sale.values())
        self.db_manager.add_sale(total_amount, sale_items)
        
        # 2. Update product stock locally
        for item in sale_items:
            current_product = self.db_manager.get_product_by_name(item['name'])
            new_stock = current_product['stock'] - item['quantity']
            self.db_manager.update_product_stock(current_product['id'], new_stock)
        
        # 3. Upload to cloud (for demonstration, we do this immediately)
        transaction_data = {
            "total_amount": float(total_amount),
            "items": sale_items
        }
        self.mongo_sync.upload_transaction(transaction_data)
        
        # 4. Clear the sale
        self.current_sale = {}
        self.update_sale_table()
        QMessageBox.information(self, "Sale Complete", "Transaction has been saved and uploaded.")
    
    def add_product(self):
        """Adds a new product to the local and cloud databases."""
        name = self.product_name_input.text()
        price = float(self.product_price_input.text())
        stock = int(self.product_stock_input.text())
        low_stock_threshold = 5 # Default value

        # Add to local MySQL
        self.db_manager.add_product(name, price, stock, low_stock_threshold)
        
        # Upload to MongoDB
        product_data = {
            "name": name,
            "price": price,
            "stock": stock,
            "low_stock_threshold": low_stock_threshold
        }
        self.mongo_sync.products_collection.insert_one(product_data)
        
        QMessageBox.information(self, "Success", f"Product '{name}' added successfully!")
        self.load_products() # Refresh product list



# import threading
# from PyQt6.QtWidgets import (
#     QMainWindow, QTabWidget, QWidget, QVBoxLayout, QHBoxLayout,
#     QLabel, QLineEdit, QPushButton, QListWidget, QFormLayout,
#     QTableWidget, QTableWidgetItem, QMessageBox
# )
# from PyQt6.QtCore import pyqtSignal, QObject
# from pos_app.services.db_manager import DBManager
# # from pos_app.services.mongo_sync import MongoSync  # MongoDB commented

# class DBWorker(QObject):
#     """Background worker for connecting to DB."""
#     db_connected = pyqtSignal()
#     db_failed = pyqtSignal(str)

#     def __init__(self, db_manager):
#         super().__init__()
#         self.db_manager = db_manager

#     def connect(self):
#         """Connects to MySQL and emits signals."""
#         try:
#             if self.db_manager.connect():
#                 print("[DEBUG] MySQL connected.")
#                 self.db_connected.emit()
#             else:
#                 self.db_failed.emit("Failed to connect to MySQL")
#         except Exception as e:
#             self.db_failed.emit(str(e))


# class POSMainWindow(QMainWindow):
#     """POS Main Window with proper async DB connection using signals."""

#     def __init__(self):
#         super().__init__()
#         print("[DEBUG] Initializing POSMainWindow...")
#         self.setWindowTitle("Point of Sale System")
#         self.setGeometry(100, 100, 800, 600)

#         # DB manager
#         self.db_manager = DBManager(
#             host="localhost",
#             user="root",
#             password="123456",
#             database="pos_db"
#         )

#         # MongoDB (commented)
#         # self.mongo_sync = ...

#         self.current_sale = {}

#         # UI
#         self.init_ui()

#         # DB worker
#         self.db_worker = DBWorker(self.db_manager)
#         self.db_worker.db_connected.connect(self.on_db_connected)
#         self.db_worker.db_failed.connect(self.on_db_failed)

#         # Start DB connection in a separate thread
#         threading.Thread(target=self.db_worker.connect, daemon=True).start()

#     # -------------------- Signals --------------------
#     def on_db_connected(self):
#         print("[DEBUG] POSMainWindow: DB connected, loading products...")
#         self.load_products()

#     def on_db_failed(self, error):
#         print(f"[DEBUG] POSMainWindow: DB connection failed: {error}")
#         QMessageBox.critical(self, "Database Error", f"Cannot connect to database:\n{error}")

#     # -------------------- UI --------------------
#     def init_ui(self):
#         self.tabs = QTabWidget()
#         self.setCentralWidget(self.tabs)

#         self.sales_tab = QWidget()
#         self.inventory_tab = QWidget()

#         self.tabs.addTab(self.sales_tab, "Sales")
#         self.tabs.addTab(self.inventory_tab, "Inventory")

#         self.setup_sales_tab()
#         self.setup_inventory_tab()
#         print("[DEBUG] POSMainWindow UI initialized.")

#     def setup_sales_tab(self):
#         layout = QHBoxLayout()

#         # Left: Products
#         product_layout = QVBoxLayout()
#         self.product_search_input = QLineEdit()
#         self.product_search_input.setPlaceholderText("Search Product...")
#         self.product_list_widget = QListWidget()
#         self.product_list_widget.itemClicked.connect(self.add_product_to_sale)

#         product_layout.addWidget(QLabel("Products"))
#         product_layout.addWidget(self.product_search_input)
#         product_layout.addWidget(self.product_list_widget)

#         # Right: Sale Table
#         sale_layout = QVBoxLayout()
#         self.sale_table = QTableWidget()
#         self.sale_table.setColumnCount(4)
#         self.sale_table.setHorizontalHeaderLabels(["Item", "Price", "Qty", "Subtotal"])
#         self.sale_table.horizontalHeader().setStretchLastSection(True)

#         self.total_label = QLabel("Total: $0.00")
#         process_sale_button = QPushButton("Process Sale")
#         process_sale_button.clicked.connect(self.process_sale)

#         sale_layout.addWidget(QLabel("Current Sale"))
#         sale_layout.addWidget(self.sale_table)
#         sale_layout.addWidget(self.total_label)
#         sale_layout.addWidget(process_sale_button)

#         layout.addLayout(product_layout, 1)
#         layout.addLayout(sale_layout, 2)

#         self.sales_tab.setLayout(layout)

#     def setup_inventory_tab(self):
#         layout = QVBoxLayout()

#         form = QFormLayout()
#         self.product_name_input = QLineEdit()
#         self.product_price_input = QLineEdit()
#         self.product_stock_input = QLineEdit()

#         add_button = QPushButton("Add Product")
#         add_button.clicked.connect(self.add_product)

#         form.addRow("Name:", self.product_name_input)
#         form.addRow("Price:", self.product_price_input)
#         form.addRow("Stock:", self.product_stock_input)

#         layout.addLayout(form)
#         layout.addWidget(add_button)

#         self.inventory_tab.setLayout(layout)

#     # -------------------- DB & Sale Methods --------------------
#     def load_products(self):
#         try:
#             products = self.db_manager.get_all_products()
#             self.product_list_widget.clear()
#             for p in products:
#                 self.product_list_widget.addItem(f"{p['name']} - ${p['price']:.2f}")
#             print(f"[DEBUG] Loaded {len(products)} products.")
#         except Exception as e:
#             print(f"[DEBUG] Error loading products: {e}")

#     def add_product_to_sale(self, item):
#         name = item.text().split(" - ")[0]
#         try:
#             product = self.db_manager.get_product_by_name(name)
#             if not product:
#                 return
#             if name in self.current_sale:
#                 self.current_sale[name]['quantity'] += 1
#             else:
#                 self.current_sale[name] = {
#                     'name': product['name'],
#                     'price': float(product['price']),
#                     'quantity': 1,
#                     'product_id': product['id']
#                 }
#             self.update_sale_table()
#         except Exception as e:
#             print(f"[DEBUG] Error adding product to sale: {e}")

#     def update_sale_table(self):
#         self.sale_table.setRowCount(0)
#         total = 0
#         for name, data in self.current_sale.items():
#             row = self.sale_table.rowCount()
#             self.sale_table.insertRow(row)
#             subtotal = data['price'] * data['quantity']
#             total += subtotal
#             self.sale_table.setItem(row, 0, QTableWidgetItem(name))
#             self.sale_table.setItem(row, 1, QTableWidgetItem(f"${data['price']:.2f}"))
#             self.sale_table.setItem(row, 2, QTableWidgetItem(str(data['quantity'])))
#             self.sale_table.setItem(row, 3, QTableWidgetItem(f"${subtotal:.2f}"))
#         self.total_label.setText(f"Total: ${total:.2f}")

#     def process_sale(self):
#         if not self.current_sale:
#             QMessageBox.warning(self, "No Items", "Please add items to the sale.")
#             return
#         total_amount = sum(d['price']*d['quantity'] for d in self.current_sale.values())
#         try:
#             self.db_manager.add_sale(total_amount, list(self.current_sale.values()))
#             for d in self.current_sale.values():
#                 product = self.db_manager.get_product_by_name(d['name'])
#                 new_stock = product['stock'] - d['quantity']
#                 self.db_manager.update_product_stock(product['id'], new_stock)
#             print("[DEBUG] Sale processed successfully.")
#         except Exception as e:
#             print(f"[DEBUG] Error processing sale: {e}")
#         self.current_sale = {}
#         self.update_sale_table()
#         QMessageBox.information(self, "Sale Complete", "Transaction saved locally.")

#     def add_product(self):
#         try:
#             name = self.product_name_input.text()
#             price = float(self.product_price_input.text())
#             stock = int(self.product_stock_input.text())
#             self.db_manager.add_product(name, price, stock, low_stock_threshold=5)
#             QMessageBox.information(self, "Success", f"Product '{name}' added successfully!")
#             self.load_products()
#         except Exception as e:
#             print(f"[DEBUG] Error adding product: {e}")
#             QMessageBox.warning(self, "Error", f"Failed to add product: {e}")
