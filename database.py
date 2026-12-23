import sqlite3

DB = "support.db"


def init_db():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            customer TEXT NOT NULL,
            status TEXT NOT NULL,
            eta TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversation_turns (
            customer TEXT NOT NULL,
            event TEXT NOT NULL,
            question TEXT NOT NULL,
            reply TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            embedding TEXT NOT NULL,
            PRIMARY KEY (customer, event)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS review_cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer TEXT NOT NULL,
            event TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE (customer, event)
        )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO orders
        VALUES ('A101', 'A', 'Shipped', '2 days')
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO orders
        VALUES ('B202', 'B', 'Processing', NULL)
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print("Database initialized.")