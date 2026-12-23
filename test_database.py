import sqlite3

conn = sqlite3.connect("support.db")
print("Database opened.")

conn.close()
print("Database closed.")

conn = sqlite3.connect("support.db")
print("Database reopened successfully.")

cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM orders")
print("\nNumber of persisted orders:", cursor.fetchone()[0])


def test_order(customer, order):
    cursor.execute("""
        SELECT status, eta FROM orders
        WHERE customer = ? AND order_id = ?
    """, (customer, order))

    result = cursor.fetchone()

    print(f"\nCustomer {customer} requesting order {order}:")

    if result is None:
        print("Status: Unavailable")
    else:
        print("Status:", result[0])

        if result[1] is not None:
            print("Estimated delivery:", result[1])


test_order("A", "A101")
test_order("B", "A101")
test_order("B", "B202")

conn.close()