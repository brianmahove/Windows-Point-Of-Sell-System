import mysql.connector

class DBManager:
    """Manages connections and queries to the local MySQL database."""

    def __init__(self, host, user, password, database):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.connection = None

    def connect(self):
        """Establishes a connection to the database."""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            print("Successfully connected to MySQL.")
            return True
        except mysql.connector.Error as err:
            print(f"Error connecting to MySQL: {err}")
            return False

    def close(self):
        """Closes the database connection."""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("MySQL connection closed.")

    def get_user(self, username):
        """Fetches a user by username for login authentication."""
        cursor = self.connection.cursor(dictionary=True)
        query = "SELECT * FROM users WHERE username = %s"
        cursor.execute(query, (username,))
        user = cursor.fetchone()
        cursor.close()
        return user

    def get_all_products(self):
        """Retrieves all products from the database."""
        cursor = self.connection.cursor(dictionary=True)
        query = "SELECT * FROM products"
        cursor.execute(query)
        products = cursor.fetchall()
        cursor.close()
        return products
    
    def get_product_by_name(self, name):
        """Fetches a single product by name."""
        cursor = self.connection.cursor(dictionary=True)
        query = "SELECT * FROM products WHERE name = %s"
        cursor.execute(query, (name,))
        product = cursor.fetchone()
        cursor.close()
        return product

    def add_product(self, name, price, stock, low_stock_threshold):
        """Adds a new product to the database."""
        cursor = self.connection.cursor()
        query = "INSERT INTO products (name, price, stock, low_stock_threshold) VALUES (%s, %s, %s, %s)"
        values = (name, price, stock, low_stock_threshold)
        cursor.execute(query, values)
        self.connection.commit()
        cursor.close()

    def update_product_stock(self, product_id, new_stock):
        """Updates the stock of a product."""
        cursor = self.connection.cursor()
        query = "UPDATE products SET stock = %s WHERE id = %s"
        values = (new_stock, product_id)
        cursor.execute(query, values)
        self.connection.commit()
        cursor.close()

    def add_sale(self, total_amount, items):
        """Adds a new transaction and its items."""
        cursor = self.connection.cursor()
        # Insert into transactions table
        query_sale = "INSERT INTO transactions (total_amount) VALUES (%s)"
        cursor.execute(query_sale, (total_amount,))
        transaction_id = cursor.lastrowid

        # Insert into transaction_items table
        query_items = "INSERT INTO transaction_items (transaction_id, product_id, quantity, price_at_sale) VALUES (%s, %s, %s, %s)"
        for item in items:
            product = self.get_product_by_name(item['name'])
            values = (transaction_id, product['id'], item['quantity'], item['price'])
            cursor.execute(query_items, values)

        self.connection.commit()
        cursor.close()
        return transaction_id