import sqlite3
import requests
import json
import math

from mcp.server.fastmcp import FastMCP
from database import DB, init_db

mcp = FastMCP(
    "Customer Support",
    host="127.0.0.1",
    port=3333
)

@mcp.tool()
def get_order_status(customer: str, order: str) -> str:
    """Get the status of an order belonging to the customer."""

    conn = sqlite3.connect(DB)

    result = conn.execute("""
        SELECT status, eta FROM orders
        WHERE customer = ? AND order_id = ?
    """, (customer, order)).fetchone()

    conn.close()

    if result is None:
        return "Unavailable"

    if result[1] is None:
        return result[0]

    return result[0] + ". ETA: " + result[1]

@mcp.tool()
def policy(topic: str) -> str:
    """Get store policy: shipping, returns or damage."""

    policies = {
        "shipping": "Standard shipping takes 3 to 5 business days.",

        "returns": "Unopened items may be returned within 30 days of delivery. Staff review all refunds.",

        "damage": "Keep the packaging and request a staff inspection."
    }

    return policies.get(topic.lower(), "Unknown policy")

def get_embedding(text):
    response = requests.post(
        "http://127.0.0.1:11434/api/embed",
        json={
            "model": "all-minilm",
            "input": text
        },
        timeout=60
    )

    response.raise_for_status()

    return response.json()["embeddings"][0]


def cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))

    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))

    if norm_a == 0 or norm_b == 0:
        return 0

    return dot / (norm_a * norm_b)

@mcp.tool()
def remember(customer: str, event: str, question: str, reply: str) -> str:
    """Save one conversation turn per customer and event."""

    conn = sqlite3.connect(DB)

    existing = conn.execute("""
        SELECT event FROM conversation_turns
        WHERE customer = ? AND event = ?
    """, (customer, event)).fetchone()

    if existing is not None:
        conn.close()
        return "Already saved"

    embedding = get_embedding(question + " " + reply)

    conn.execute("""
        INSERT OR IGNORE INTO conversation_turns
        (customer, event, question, reply, embedding)
        VALUES (?, ?, ?, ?, ?)
    """, (customer, event, question, reply, json.dumps(embedding)))

    conn.commit()
    conn.close()

    return "Conversation saved"

@mcp.tool()
def recall(customer: str, question: str) -> str:
    """Retrieve the latest and most relevant turns for this customer."""

    conn = sqlite3.connect(DB)

    rows = conn.execute("""
        SELECT event, question, reply, embedding
        FROM conversation_turns
        WHERE customer = ?
        ORDER BY timestamp DESC, rowid DESC
    """, (customer,)).fetchall()

    conn.close()

    if not rows:
        return "No conversation history"

    query_embedding = get_embedding(question)

    latest = rows[0]
    best = latest
    best_score = -2

    for row in rows:
        embedding = json.loads(row[3])
        score = cosine_similarity(query_embedding, embedding)

        if score > best_score:
            best_score = score
            best = row

    history = [
        {"question": latest[1], "reply": latest[2]}
    ]

    if best[0] != latest[0]:
        history.append({
            "question": best[1],
            "reply": best[2]
        })

    return json.dumps(history)

@mcp.tool()
def request_review(customer: str, event: str) -> str:
    """Create a staff review case and return its reference."""

    conn = sqlite3.connect(DB)

    conn.execute("""
        INSERT OR IGNORE INTO review_cases (customer, event)
        VALUES (?, ?)
    """, (customer, event))

    result = conn.execute("""
        SELECT id FROM review_cases
        WHERE customer = ? AND event = ?
    """, (customer, event)).fetchone()

    conn.commit()
    conn.close()

    return "CASE-" + str(result[0])

if __name__ == "__main__":
    init_db()
    mcp.run(transport="streamable-http")