import sqlite3
import os
from datetime import datetime

# ========================= DATABASE PATH =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
DB_PATH = os.path.join(BASE_DIR, "database.db")
print("DB Path =", DB_PATH)

# ========================= INITIALIZE DATABASE =========================
def init_db():
    """Initialize database and tables + ensure missing columns exist."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # --- USERS TABLE ---
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT,
            last_name TEXT,
            email TEXT UNIQUE,
            password TEXT,
            age INTEGER,
            birthday TEXT,
            phone TEXT,
            barangay TEXT,
            city TEXT,  
            province TEXT,
            postal_code TEXT,
            address TEXT,
            profile_img TEXT DEFAULT ''
        )
    ''')

    # --- PRODUCTS TABLE ---
    cur.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price REAL,
            category TEXT,
            img TEXT,
            stock INTEGER DEFAULT 0,
            description TEXT DEFAULT ''
        )
    ''')

    # --- CART TABLE ---
    cur.execute('''
        CREATE TABLE IF NOT EXISTS cart (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT,
            product_name TEXT,
            price REAL,
            quantity INTEGER
        )
    ''')

    # --- ORDERS TABLE ---
    cur.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT,
            status TEXT DEFAULT 'Processing',
            total_amount REAL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # --- ORDER ITEMS TABLE ---
    cur.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            product_name TEXT,
            price REAL,
            quantity INTEGER,
            FOREIGN KEY(order_id) REFERENCES orders(id)
        )
    ''')

    # --- BROWSING HISTORY TABLE ---
    cur.execute('''
        CREATE TABLE IF NOT EXISTS browsing_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT,
            product_name TEXT,
            price REAL,
            img TEXT,
            viewed_on TEXT
        )
    ''')

    conn.commit()
    conn.close()

init_db()

# ========================= CART =========================
def get_cart_by_user(user_email):
    """Retrieve saved cart for a user."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT product_name, price, quantity FROM cart WHERE user_email=?", (user_email,))
    rows = cur.fetchall()
    conn.close()
    return [{"name": r[0], "price": r[1], "quantity": r[2]} for r in rows]

def save_cart_for_user(user_email, cart_items):
    """Save entire cart (replacing old items)."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM cart WHERE user_email=?", (user_email,))
    for item in cart_items:
        cur.execute("""
            INSERT INTO cart (user_email, product_name, price, quantity)
            VALUES (?, ?, ?, ?)
        """, (user_email, item["name"], item["price"], item["quantity"]))
    conn.commit()
    conn.close()

def remove_cart_items(user_email, item_names):
    """Remove multiple cart items."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    for name in item_names:
        cur.execute("DELETE FROM cart WHERE user_email=? AND product_name=?", (user_email, name))
    conn.commit()
    conn.close()

# ========================= CHECKOUT =========================
def checkout_cart(user_email, selected_items):
    """Process checkout: create order, reduce stock, remove items."""
    if not selected_items:
        return None

    # Step 1: convert item structure
    items_for_db = [
        {'name': i['name'], 'price': i['price'], 'quantity': i['quantity']}
        for i in selected_items
    ]

    # Step 2: Create order
    order_id = add_order_full(user_email, items_for_db)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Step 3: Update stock
    for item in items_for_db:
        cur.execute("""
            UPDATE products
            SET stock = CASE
                WHEN stock - ? < 0 THEN 0
                ELSE stock - ?
            END
            WHERE name=?
        """, (item['quantity'], item['quantity'], item['name']))

    # Step 4: Remove items from cart
    for item in items_for_db:
        cur.execute("DELETE FROM cart WHERE user_email=? AND product_name=?", (user_email, item['name']))

    conn.commit()
    conn.close()

    return order_id

# ========================= BROWSING HISTORY =========================
def add_browsing_history(user_email, product_name, price, img):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO browsing_history (user_email, product_name, price, img, viewed_on)
        VALUES (?, ?, ?, ?, ?)
    """, (user_email, product_name, price, img, datetime.now().strftime("%Y-%m-%d")))
    conn.commit()
    conn.close()

def get_browsing_history_by_user(user_email):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        SELECT product_name, price, img, viewed_on
        FROM browsing_history
        WHERE user_email=?
        ORDER BY id DESC
        LIMIT 50
    """, (user_email,))
    rows = cur.fetchall()
    conn.close()
    return [{"name": r[0], "price": r[1], "img": r[2], "date": r[3]} for r in rows]

def clear_user_browsing_history(user_email):
    """Delete all browsing history records for the user."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM browsing_history WHERE user_email=?", (user_email,))
    conn.commit()
    conn.close()

def clear_user_browsing_history(user_email):
    """Delete all browsing history for this user."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM browsing_history WHERE user_email=?", (user_email,))
    conn.commit()
    conn.close()

# ========================= USERS =========================
def add_user(first_name, last_name, email, password, age=None, birthday=None):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        cur.execute('''
            INSERT INTO users (first_name, last_name, email, password, age, birthday)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (first_name, last_name, email, password, age, birthday))
        conn.commit()
        return True
    except Exception as e:
        print("Add user failed:", e)
        return False
    finally:
        conn.close()

def find_user_by_email(email):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE email=?", (email,))
    row = cur.fetchone()
    conn.close()
    if row:
        keys = ["id","first_name","last_name","email","password","age",
                "birthday","phone","barangay","city","province",
                "postal_code","address","profile_img"]
        return dict(zip(keys, row))
    return None

def get_all_users():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")
    rows = cur.fetchall()
    conn.close()
    keys = ["id","first_name","last_name","email","password","age",
            "birthday","phone","barangay","city","province",
            "postal_code","address","profile_img"]
    return [dict(zip(keys, row)) for row in rows]

def update_user_profile(email, first_name=None, last_name=None, age=None, birthday=None,
                        phone=None, barangay=None, city=None, province=None,
                        postal_code=None, address=None, profile_img=None):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    fields, values = [], []
    for key, val in [("first_name", first_name), ("last_name", last_name), ("age", age),
                     ("birthday", birthday), ("phone", phone), ("barangay", barangay),
                     ("city", city), ("province", province), ("postal_code", postal_code),
                     ("address", address), ("profile_img", profile_img)]:
        if val is not None:
            fields.append(f"{key}=?")
            values.append(val)
    if fields:
        sql = f"UPDATE users SET {', '.join(fields)} WHERE email=?"
        values.append(email)
        cur.execute(sql, values)
        conn.commit()
    conn.close()

def update_user_profile_with_img(email, profile_img_path):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("UPDATE users SET profile_img=? WHERE email=?", (profile_img_path, email))
    conn.commit()
    conn.close()

# ========================= PRODUCTS =========================
def get_all_products():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id, name, price, category, img, stock, description FROM products")
    rows = cur.fetchall()
    conn.close()
    return [{"id": r[0], "name": r[1], "price": r[2], "category": r[3],
             "img": r[4], "stock": r[5], "description": r[6]} for r in rows]

def add_product(name, category, price, img="default.png", stock=0, desc=""):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO products (name, category, price, img, stock, description)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, category, price, img, stock, desc))
    conn.commit()
    conn.close()

def update_product(old_name, name, category, price, img, stock, desc):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        UPDATE products
        SET name=?, category=?, price=?, img=?, stock=?, description=?
        WHERE name=?
    """, (name, category, price, img, stock, desc, old_name))
    conn.commit()
    conn.close()

def delete_product_db(product_id):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM products WHERE id=?", (product_id,))
    conn.commit()
    conn.close()

def get_product_by_name(name):
    """Fetch full product info from the database by name."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        SELECT id, name, price, category, img, stock, description
        FROM products
        WHERE name=?
    """, (name,))
    row = cur.fetchone()
    conn.close()
    if row:
        keys = ["id", "name", "price", "category", "img", "stock", "description"]
        return dict(zip(keys, row))
    return None


# ========================= ORDERS =========================
# ========================= ORDERS =========================
def get_all_orders():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        SELECT 
            o.id,
            o.user_email,
            oi.product_name,
            oi.quantity,
            oi.price * oi.quantity AS total,
            o.status
        FROM orders o
        JOIN order_items oi ON o.id = oi.order_id
        ORDER BY o.id DESC
    """)

    rows = cur.fetchall()
    conn.close()

    return [
        {
            "order_id": r[0],
            "email": r[1],
            "product": r[2],
            "quantity": r[3],
            "total": r[4],
            "status": r[5]
        }
        for r in rows
    ]

def add_order_full(user_email, items):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total_amount = sum(i['price'] * i['quantity'] for i in items)
    cur.execute("""
        INSERT INTO orders (user_email, total_amount, status, created_at)
        VALUES (?, ?, ?, ?)
    """, (user_email, total_amount, "To Ship", now))
    order_id = cur.lastrowid
    for item in items:
        cur.execute("""
            INSERT INTO order_items (order_id, product_name, price, quantity)
            VALUES (?, ?, ?, ?)
        """, (order_id, item['name'], item['price'], item['quantity']))
    conn.commit()
    conn.close()
    return order_id

def get_orders_by_user_full(user_email):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        SELECT id, status, total_amount, created_at
        FROM orders
        WHERE user_email=?
        ORDER BY id DESC
    """, (user_email,))
    orders_data = cur.fetchall()
    orders = []
    for order_id, status, total, created_at in orders_data:
        cur.execute("""
            SELECT product_name, price, quantity
            FROM order_items
            WHERE order_id=?
        """, (order_id,))
        items = [{'name': r[0], 'price': r[1], 'quantity': r[2]} for r in cur.fetchall()]
        orders.append({'id': order_id, 'status': status, 'total_amount': total,
                       'created_at': created_at, 'items': items})
    conn.close()
    return orders

def update_order_status(order_id, new_status):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("UPDATE orders SET status=? WHERE id=?", (new_status, order_id))
    conn.commit()
    conn.close()
