"""
Setup script to ensure all three databases (MySQL, PostgreSQL, SQLite)
have the same schema and data for Group 10 project.
"""

import json
import mysql.connector
import psycopg2
import sqlite3
import os

# ─── Shared Schema & Data ─────────────────────────────────────────────

CUSTOMERS = [
    (1, "Alice", 28, {"theme": "dark", "notifications": True, "language": "en"}),
    (2, "Bob", 35, {"theme": "light", "notifications": False, "language": "en"}),
    (3, "Charlie", None, {"theme": "dark", "language": "fr"}),
    (4, "Diana", 22, {"notifications": True, "language": "es"}),
    (5, "Ethan", 40, None),
]

PRODUCTS = [
    (1, "Laptop", 1200.00),
    (2, "Phone", 800.00),
    (3, "Headphones", 150.00),
    (4, "Keyboard", 100.00),
    (5, "Mouse", 50.00),
]

ORDERS = [
    (1, 1, "2024-01-10"),
    (2, 2, "2024-01-12"),
    (3, 1, "2024-01-15"),
    (4, 3, "2024-01-20"),
    (5, 4, "2024-01-25"),
]

ORDER_DETAILS = [
    (1, 1, 1, 1),
    (2, 1, 5, 2),
    (3, 2, 2, 1),
    (4, 3, 3, 2),
    (5, 4, 4, 1),
    (6, 5, 2, 1),
]


def setup_mysql():
    """Set up MySQL database with all tables and data."""
    print("🔧 Setting up MySQL...")
    conn = mysql.connector.connect(host="127.0.0.1", user="root", password="")
    cursor = conn.cursor()

    cursor.execute("CREATE DATABASE IF NOT EXISTS Group_10DB")
    cursor.execute("USE Group_10DB")

    # Create tables
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INT PRIMARY KEY AUTO_INCREMENT,
            name VARCHAR(100) NOT NULL,
            age INT,
            preferences JSON
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INT PRIMARY KEY AUTO_INCREMENT,
            name VARCHAR(100) NOT NULL,
            price DECIMAL(10, 2)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INT PRIMARY KEY AUTO_INCREMENT,
            customer_id INT,
            order_date DATE,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_details (
            id INT PRIMARY KEY AUTO_INCREMENT,
            order_id INT,
            product_id INT,
            quantity INT,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    """)

    # Insert data only if tables are empty
    cursor.execute("SELECT COUNT(*) FROM customers")
    if cursor.fetchone()[0] == 0:
        for c in CUSTOMERS:
            prefs = json.dumps(c[3]) if c[3] else None
            cursor.execute(
                "INSERT INTO customers (id, name, age, preferences) VALUES (%s, %s, %s, %s)",
                (c[0], c[1], c[2], prefs),
            )
    else:
        # Update preferences on existing rows if they are NULL
        for c in CUSTOMERS:
            prefs = json.dumps(c[3]) if c[3] else None
            cursor.execute(
                "UPDATE customers SET preferences = %s WHERE id = %s AND preferences IS NULL",
                (prefs, c[0]),
            )

    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        for p in PRODUCTS:
            cursor.execute(
                "INSERT INTO products (id, name, price) VALUES (%s, %s, %s)", p
            )

    cursor.execute("SELECT COUNT(*) FROM orders")
    if cursor.fetchone()[0] == 0:
        for o in ORDERS:
            cursor.execute(
                "INSERT INTO orders (id, customer_id, order_date) VALUES (%s, %s, %s)",
                o,
            )

    cursor.execute("SELECT COUNT(*) FROM order_details")
    if cursor.fetchone()[0] == 0:
        for od in ORDER_DETAILS:
            cursor.execute(
                "INSERT INTO order_details (id, order_id, product_id, quantity) VALUES (%s, %s, %s, %s)",
                od,
            )

    conn.commit()
    cursor.close()
    conn.close()
    print("  ✅ MySQL ready — Group_10DB with 4 tables")


def setup_postgres():
    """Set up PostgreSQL database with all tables and data."""
    print("🔧 Setting up PostgreSQL...")
    conn = psycopg2.connect(
        host="localhost", dbname="GROUP_10DB", user="postgres", password="postgres"
    )
    cursor = conn.cursor()

    # Create tables
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            age INT,
            preferences JSONB
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            price DECIMAL(10, 2)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id SERIAL PRIMARY KEY,
            customer_id INT REFERENCES customers(id),
            order_date DATE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_details (
            id SERIAL PRIMARY KEY,
            order_id INT REFERENCES orders(id),
            product_id INT REFERENCES products(id),
            quantity INT
        )
    """)

    # Insert data only if tables are empty
    cursor.execute("SELECT COUNT(*) FROM customers")
    if cursor.fetchone()[0] == 0:
        for c in CUSTOMERS:
            prefs = json.dumps(c[3]) if c[3] else None
            cursor.execute(
                "INSERT INTO customers (id, name, age, preferences) VALUES (%s, %s, %s, %s)",
                (c[0], c[1], c[2], prefs),
            )
    else:
        # Update preferences on existing rows if they are NULL
        for c in CUSTOMERS:
            prefs = json.dumps(c[3]) if c[3] else None
            cursor.execute(
                "UPDATE customers SET preferences = %s WHERE id = %s AND preferences IS NULL",
                (prefs, c[0]),
            )

    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        for p in PRODUCTS:
            cursor.execute(
                "INSERT INTO products (id, name, price) VALUES (%s, %s, %s)", p
            )

    cursor.execute("SELECT COUNT(*) FROM orders")
    if cursor.fetchone()[0] == 0:
        for o in ORDERS:
            cursor.execute(
                "INSERT INTO orders (id, customer_id, order_date) VALUES (%s, %s, %s)",
                o,
            )

    cursor.execute("SELECT COUNT(*) FROM order_details")
    if cursor.fetchone()[0] == 0:
        for od in ORDER_DETAILS:
            cursor.execute(
                "INSERT INTO order_details (id, order_id, product_id, quantity) VALUES (%s, %s, %s, %s)",
                od,
            )

    conn.commit()
    cursor.close()
    conn.close()
    print("  ✅ PostgreSQL ready — GROUP_10DB with 4 tables")


def setup_sqlite():
    """Set up SQLite database with all tables and data."""
    print("🔧 Setting up SQLite...")
    db_path = os.path.join(os.path.dirname(__file__), "Group_10DB.db")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            age INTEGER,
            preferences TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            order_date TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_details (
            id INTEGER PRIMARY KEY,
            order_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    """)

    # Insert data only if tables are empty
    cursor.execute("SELECT COUNT(*) FROM customers")
    if cursor.fetchone()[0] == 0:
        for c in CUSTOMERS:
            prefs = json.dumps(c[3]) if c[3] else None
            cursor.execute(
                "INSERT INTO customers (id, name, age, preferences) VALUES (?, ?, ?, ?)",
                (c[0], c[1], c[2], prefs),
            )
    else:
        # Update preferences on existing rows if they are NULL
        for c in CUSTOMERS:
            prefs = json.dumps(c[3]) if c[3] else None
            cursor.execute(
                "UPDATE customers SET preferences = ? WHERE id = ? AND preferences IS NULL",
                (prefs, c[0]),
            )

    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO products (id, name, price) VALUES (?, ?, ?)", PRODUCTS
        )

    cursor.execute("SELECT COUNT(*) FROM orders")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO orders (id, customer_id, order_date) VALUES (?, ?, ?)", ORDERS
        )

    cursor.execute("SELECT COUNT(*) FROM order_details")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO order_details (id, order_id, product_id, quantity) VALUES (?, ?, ?, ?)",
            ORDER_DETAILS,
        )

    conn.commit()
    cursor.close()
    conn.close()
    print(f"  ✅ SQLite ready — {db_path}")


if __name__ == "__main__":
    print("=" * 50)
    print("  Group 10 — Database Setup")
    print("=" * 50)
    setup_mysql()
    setup_postgres()
    setup_sqlite()
    print("\n🎉 All three databases are ready!")
