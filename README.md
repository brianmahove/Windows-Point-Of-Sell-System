# 💻 Windows Point of Sale (POS) System

A **Windows-based Point of Sale (POS)** application built with **Python**, designed to help retail businesses manage daily sales, inventory, and product data efficiently.  
This project provides a simple, modern, and extensible foundation for managing store transactions with database integration.

---

## 🚀 Features

- 🧾 **Sales Processing** – Add, edit, and complete customer transactions.  
- 📦 **Inventory Management** – Track stock levels, update quantities, and manage product details.  
- 👥 **User Management** – Supports multiple users or cashiers.  
- 🧠 **Database Connectivity Check** – Includes scripts (`check_connection.py`, `test_db.py`) to verify and test the database.  
- 💾 **Persistent Data Storage** – Stores all product and sales data using a relational database (e.g., SQLite/MySQL).  
- 🪟 **Windows Compatible** – Built and tested for Windows desktop environments.  

---

## 🗂️ Project Structure

Windows-Point-Of-Sell-System/
│
├── db_scripts/ # Database schema and setup scripts
├── pos_app/ # Core application logic and UI components
├── venv/ # Virtual environment (excluded in .gitignore)
│
├── check_connection.py # Checks DB connectivity
├── test_db.py # Database test utilities
├── requirements.txt # Project dependencies
├── .gitignore
└── README.md

yaml
Copy code

---

## ⚙️ Installation & Setup

### Prerequisites
Make sure you have the following installed:
- Python 3.8 or higher
- pip (Python package manager)

### Steps
1. **Clone this repository**
   ```bash
   git clone https://github.com/brianmahove/Windows-Point-Of-Sell-System.git
   cd Windows-Point-Of-Sell-System
Create and activate a virtual environment

python -m venv venv
venv\Scripts\activate   # for Windows
Install dependencies

pip install -r requirements.txt
Run the app

python pos_app/main.py
🧩 Database Setup
The db_scripts folder contains SQL scripts for creating tables and initializing the database.

Run check_connection.py to confirm your database connection before starting the app.

You can use SQLite for local testing or connect to MySQL/PostgreSQL for production.

🧠 Future Improvements
Add customer and supplier management modules.

Generate printable sales receipts and daily reports.

Implement role-based authentication (Admin, Cashier).

Integrate barcode scanner and receipt printer.

Add analytics dashboard for insights and trends.

🧑‍💻 Author
Brian Mahove

🪪 License
This project is open-source and available under the MIT License.

⭐ If you like this project, give it a star on GitHub and check out my other repositories!







