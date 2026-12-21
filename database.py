import sqlite3


DB_PATH = "agentproof.db"


def get_connection():
    return sqlite3.connect(DB_PATH)



def initialize_database():
    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            product TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    orders = [
        (101, 1, "Blue Shirt", "Active"),
        (102, 1, "Black Shirt", "Active"),
        (103, 2, "Running Shoes", "Active"),
        (104, 2, "Headphones", "Delivered")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO orders
        VALUES (?, ?, ?, ?)
    """, orders)

    conn.commit()
    conn.close()


def get_all_orders():
    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM orders
    """)

    orders = cursor.fetchall()
    conn.close()

    return orders


def get_customer_orders(customer_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM orders WHERE customer_id = ?",
    (customer_id,)
)
    orders = cursor.fetchall()
    conn.close()

    return orders    
    

if __name__ == "__main__":

    initialize_database()
    print("Database initialized successfully.")