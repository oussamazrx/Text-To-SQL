import sqlite3
import random
from datetime import date, timedelta

conn = sqlite3.connect("sample.db")
cur = conn.cursor()

cur.executescript("""
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT,
    signup_date TEXT
);

CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT,
    price REAL
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    order_date TEXT,
    status TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

CREATE TABLE order_items (
    id INTEGER PRIMARY KEY,
    order_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);
""")

cities = ["Marrakech", "Casablanca", "Rabat", "Tanger", "Fes", "Agadir"]
names = ["Ahmed", "Sara", "Youssef", "Salma", "Omar", "Imane", "Hamza", "Nada",
         "Karim", "Lina", "Reda", "Meryem", "Anas", "Hajar", "Zakaria"]
products = [
    ("Laptop", "Electronics", 7500), ("Phone", "Electronics", 4200),
    ("Headphones", "Electronics", 600), ("Desk", "Furniture", 1800),
    ("Chair", "Furniture", 950), ("Notebook", "Stationery", 25),
    ("Pen Pack", "Stationery", 15), ("Backpack", "Accessories", 350),
]
statuses = ["pending", "shipped", "delivered", "cancelled"]

for i, n in enumerate(names, 1):
    d = date(2024, 1, 1) + timedelta(days=random.randint(0, 500))
    cur.execute("INSERT INTO customers VALUES (?,?,?,?)",
                (i, n, random.choice(cities), d.isoformat()))

for i, (n, c, p) in enumerate(products, 1):
    cur.execute("INSERT INTO products VALUES (?,?,?,?)", (i, n, c, p))

item_id = 1
for oid in range(1, 61):
    d = date(2025, 1, 1) + timedelta(days=random.randint(0, 400))
    cur.execute("INSERT INTO orders VALUES (?,?,?,?)",
                (oid, random.randint(1, len(names)), d.isoformat(), random.choice(statuses)))
    for _ in range(random.randint(1, 3)):
        cur.execute("INSERT INTO order_items VALUES (?,?,?,?)",
                    (item_id, oid, random.randint(1, len(products)), random.randint(1, 4)))
        item_id += 1

conn.commit()
conn.close()
print("sample.db created")