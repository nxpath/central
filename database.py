import sqlite3
from datetime import datetime

class Database:
    def __init__(self, db_name='pos_hp.db'):
        self.db_name = db_name
        self.init_db()
    
    def get_connection(self):
        return sqlite3.connect(self.db_name)
    
    def init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Tabel users
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL
            )
        ''')
        
        # Tabel products
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                stock INTEGER NOT NULL,
                imei TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabel transactions
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_amount REAL NOT NULL,
                user_id INTEGER NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Tabel transaction_items
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transaction_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY (transaction_id) REFERENCES transactions (id),
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        ''')
        
        # Insert default admin user
        try:
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                ('admin', 'admin123', 'admin')
            )
        except sqlite3.IntegrityError:
            pass  # User already exists
        
        # Insert sample products
        sample_products = [
            ('Samsung Galaxy A13', 2500000, 10, '123456789012347'),
            ('Xiaomi Redmi 10', 2200000, 15, '987654321098765')
        ]
        
        for product in sample_products:
            try:
                cursor.execute(
                    "INSERT INTO products (name, price, stock, imei) VALUES (?, ?, ?, ?)",
                    product
                )
            except sqlite3.IntegrityError:
                pass  # Product already exists
        
        conn.commit()
        conn.close()
    
    def get_user(self, username, password):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, role FROM users WHERE username = ? AND password = ?",
            (username, password)
        )
        user = cursor.fetchone()
        conn.close()
        return user
    
    def get_products(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products")
        products = cursor.fetchall()
        conn.close()
        return products
    
    def get_product_by_id(self, product_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        product = cursor.fetchone()
        conn.close()
        return product
    
    def get_product_by_imei(self, imei):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products WHERE imei = ?", (imei,))
        product = cursor.fetchone()
        conn.close()
        return product
    
    def add_product(self, name, price, stock, imei=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO products (name, price, stock, imei) VALUES (?, ?, ?, ?)",
            (name, price, stock, imei)
        )
        conn.commit()
        product_id = cursor.lastrowid
        conn.close()
        return product_id
    
    def update_product(self, product_id, name, price, stock, imei=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE products SET name = ?, price = ?, stock = ?, imei = ? WHERE id = ?",
            (name, price, stock, imei, product_id)
        )
        conn.commit()
        conn.close()
    
    def delete_product(self, product_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
        conn.commit()
        conn.close()
    
    def update_stock(self, product_id, quantity):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE products SET stock = stock - ? WHERE id = ?",
            (quantity, product_id)
        )
        conn.commit()
        conn.close()
    
    def add_transaction(self, user_id, items):
        conn = self.get_connection()
        cursor = conn.cursor()
        total_amount = sum(item['subtotal'] for item in items)
        
        # Insert transaction
        cursor.execute(
            "INSERT INTO transactions (total_amount, user_id) VALUES (?, ?)",
            (total_amount, user_id)
        )
        transaction_id = cursor.lastrowid
        
        # Insert transaction items
        for item in items:
            cursor.execute(
                """INSERT INTO transaction_items 
                (transaction_id, product_id, quantity, subtotal) 
                VALUES (?, ?, ?, ?)""",
                (transaction_id, item['product_id'], item['quantity'], item['subtotal'])
            )
            # Update stock
            self.update_stock(item['product_id'], item['quantity'])
        
        conn.commit()
        conn.close()
        return transaction_id
    
    def get_transactions(self, period='daily'):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if period == 'daily':
            cursor.execute("""
                SELECT t.id, t.transaction_date, t.total_amount, u.username 
                FROM transactions t 
                JOIN users u ON t.user_id = u.id 
                WHERE DATE(t.transaction_date) = DATE('now')
            """)
        elif period == 'weekly':
            cursor.execute("""
                SELECT t.id, t.transaction_date, t.total_amount, u.username 
                FROM transactions t 
                JOIN users u ON t.user_id = u.id 
                WHERE strftime('%Y-%W', t.transaction_date) = strftime('%Y-%W', 'now')
            """)
        elif period == 'monthly':
            cursor.execute("""
                SELECT t.id, t.transaction_date, t.total_amount, u.username 
                FROM transactions t 
                JOIN users u ON t.user_id = u.id 
                WHERE strftime('%Y-%m', t.transaction_date) = strftime('%Y-%m', 'now')
            """)
        
        transactions = cursor.fetchall()
        conn.close()
        return transactions
    
    def get_transaction_details(self, transaction_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.name, ti.quantity, ti.subtotal 
            FROM transaction_items ti 
            JOIN products p ON ti.product_id = p.id 
            WHERE ti.transaction_id = ?
        """, (transaction_id,))
        details = cursor.fetchall()
        conn.close()
        return details
