import json
import sqlite3
import os
import uuid
from typing import List, Dict, Any, Optional

DB_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("APP_DATA_DIR", DB_DIR)
DB_PATH = os.path.join(DATA_DIR, "store.db")
DEFAULT_DATA_PATH = os.path.join(os.path.dirname(DB_DIR), "data", "construction_products.json")


def get_connection() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        brand TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL,
        rating REAL NOT NULL,
        review_count INTEGER NOT NULL,
        stock INTEGER NOT NULL,
        sku TEXT,
        image_url TEXT,
        description TEXT,
        key_specs_json TEXT,
        features_json TEXT,
        pros_json TEXT,
        cons_json TEXT
    );
    """)

    # Check for image_url column migration if products table already exists
    cursor.execute("PRAGMA table_info(products)")
    columns = [col[1] for col in cursor.fetchall()]
    if "image_url" not in columns:
        cursor.execute("ALTER TABLE products ADD COLUMN image_url TEXT")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id TEXT NOT NULL,
        author TEXT,
        rating INTEGER,
        verified INTEGER,
        date TEXT,
        title TEXT,
        comment TEXT,
        FOREIGN KEY (product_id) REFERENCES products(id)
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS qa (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id TEXT NOT NULL,
        question TEXT NOT NULL,
        answer TEXT NOT NULL,
        FOREIGN KEY (product_id) REFERENCES products(id)
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cart (
        product_id TEXT PRIMARY KEY,
        quantity INTEGER NOT NULL DEFAULT 1,
        added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (product_id) REFERENCES products(id)
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_sessions (
        id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id TEXT PRIMARY KEY,
        customer_name TEXT NOT NULL,
        status TEXT NOT NULL,
        carrier TEXT,
        tracking_number TEXT,
        destination TEXT NOT NULL,
        estimated_delivery TEXT,
        subtotal REAL NOT NULL,
        tax REAL NOT NULL,
        total REAL NOT NULL,
        items_json TEXT NOT NULL,
        timeline_json TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    conn.commit()
    conn.close()


INITIAL_ORDERS = [
    {
        "order_id": "ORD-8821",
        "customer_name": "Apex Commercial Builders (Foreman: Mike Tyson)",
        "status": "Out for Delivery",
        "carrier": "ProBuild Jobsite Express #12",
        "tracking_number": "PB-TRK-77491",
        "destination": "Downtown Plaza Tower - Gate 3 Loading Dock, Austin TX",
        "estimated_delivery": "Today by 2:45 PM",
        "subtotal": 949.94,
        "tax": 76.00,
        "total": 1025.94,
        "items": [
            {"product_id": "PROD-102", "name": "Milwaukee M18 FUEL 1-1/8\" SDS-Plus Rotary Hammer", "quantity": 2, "price": 379.00},
            {"product_id": "PROD-106", "name": "Tapcon 1/4\" x 3-1/4\" Hex-Head Concrete Anchors (75-Pack)", "quantity": 4, "price": 27.99},
            {"product_id": "PROD-107", "name": "3M 6502QL Rugged Comfort Half Facepiece Respirator", "quantity": 2, "price": 39.99}
        ],
        "timeline": [
            {"timestamp": "Today 07:15 AM", "status": "Packed", "location": "Austin Central Distribution Hub", "note": "Staged and verified by warehouse lead"},
            {"timestamp": "Today 09:30 AM", "status": "In Transit", "location": "Austin Central Bay 4", "note": "Loaded onto ProBuild Flatbed Truck #12"},
            {"timestamp": "Today 01:10 PM", "status": "Out for Delivery", "location": "Downtown Austin Corridor", "note": "Driver dispatched; en route to Gate 3 loading dock"}
        ]
    },
    {
        "order_id": "ORD-9410",
        "customer_name": "Lone Star Tile & Flooring (Dave Miller)",
        "status": "In Transit",
        "carrier": "Freight Logistics Regional",
        "tracking_number": "FLX-88204-TX",
        "destination": "Westlake Remodel Site - 1402 Oak Ridge Dr",
        "estimated_delivery": "Tomorrow between 8:00 AM - 11:00 AM",
        "subtotal": 309.90,
        "tax": 24.79,
        "total": 334.69,
        "items": [
            {"product_id": "PROD-206", "name": "Mapei Ultraplan 1 Plus Self-Leveling Underlayment (50 lb Bag)", "quantity": 6, "price": 36.90},
            {"product_id": "PROD-207", "name": "Custom Building Products VersaBond Professional Tile Mortar", "quantity": 3, "price": 19.85},
            {"product_id": "PROD-210", "name": "Marshalltown 1/2\" x 1/2\" Square Notch Pro Stainless Flooring Trowel", "quantity": 1, "price": 28.95}
        ],
        "timeline": [
            {"timestamp": "Yesterday 04:45 PM", "status": "Confirmed", "location": "ProBuild Online Portal", "note": "Jobsite order placed by contractor"},
            {"timestamp": "Today 08:30 AM", "status": "In Transit", "location": "Round Rock Logistics Yard", "note": "Pallet shrink-wrapped and dispatched on regional route"}
        ]
    },
    {
        "order_id": "ORD-7302",
        "customer_name": "Highland Remodeling Remnants",
        "status": "Ready for Pickup",
        "carrier": "ProBuild Will-Call Counter",
        "tracking_number": "WC-PICKUP-7302",
        "destination": "ProBuild Store #104 - Contractor Bay Counter, Locker #7",
        "estimated_delivery": "Ready Now for Same-Day Pickup",
        "subtotal": 553.99,
        "tax": 44.32,
        "total": 598.31,
        "items": [
            {"product_id": "PROD-101", "name": "DeWalt 20V MAX XR Brushless Cordless Drill/Driver Kit", "quantity": 1, "price": 199.99},
            {"product_id": "PROD-105", "name": "Simpson Strong-Tie SDWS Structural Wood Screws (50-Pack)", "quantity": 2, "price": 42.50},
            {"product_id": "PROD-111", "name": "Stabila 48\" & 24\" Type 196 Magnetic Box Beam Level Set", "quantity": 1, "price": 269.00}
        ],
        "timeline": [
            {"timestamp": "Today 10:00 AM", "status": "Order Staged", "location": "Store #104 Contractor Desk", "note": "Items pulled from stock aisle 4"},
            {"timestamp": "Today 10:30 AM", "status": "Ready for Pickup", "location": "Contractor Bay Locker #7", "note": "Secure pickup locker access code sent via SMS"}
        ]
    },
    {
        "order_id": "ORD-6211",
        "customer_name": "Green Valley Masonry & Restoration",
        "status": "Delivered",
        "carrier": "ProBuild Heavy Fleet #4",
        "tracking_number": "PB-DEL-6211",
        "destination": "Riverside Historic Masonry Jobsite, Bay 2",
        "estimated_delivery": "Delivered at 11:15 AM today",
        "subtotal": 353.00,
        "tax": 28.24,
        "total": 381.24,
        "items": [
            {"product_id": "PROD-201", "name": "Prosoco Sure Klean 600 Heavy Duty Mortar & Masonry Cleaner", "quantity": 4, "price": 38.50},
            {"product_id": "PROD-203", "name": "Ridgid 14 Gal. Wet/Dry Vac with Certified OSHA HEPA", "quantity": 1, "price": 199.00}
        ],
        "timeline": [
            {"timestamp": "Today 07:00 AM", "status": "Dispatched", "location": "Austin Central Hub", "note": "Loaded onto Flatbed Fleet #4"},
            {"timestamp": "Today 11:15 AM", "status": "Delivered", "location": "Riverside Historic Jobsite Bay 2", "note": "Signed and accepted by Superintendent Carlos M."}
        ]
    }
]


def seed_orders_data(cursor, force_reload: bool = False):
    cursor.execute("SELECT COUNT(*) as count FROM orders")
    order_count = cursor.fetchone()["count"]

    if order_count > 0 and not force_reload:
        return order_count

    if force_reload:
        cursor.execute("DELETE FROM orders")

    for ord_item in INITIAL_ORDERS:
        cursor.execute("""
        INSERT OR REPLACE INTO orders (
            order_id, customer_name, status, carrier, tracking_number, destination,
            estimated_delivery, subtotal, tax, total, items_json, timeline_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            ord_item["order_id"],
            ord_item["customer_name"],
            ord_item["status"],
            ord_item["carrier"],
            ord_item["tracking_number"],
            ord_item["destination"],
            ord_item["estimated_delivery"],
            float(ord_item["subtotal"]),
            float(ord_item["tax"]),
            float(ord_item["total"]),
            json.dumps(ord_item["items"]),
            json.dumps(ord_item["timeline"])
        ))
    return len(INITIAL_ORDERS)


def seed_database(json_path: str = DEFAULT_DATA_PATH, force_reload: bool = False):
    init_db()
    conn = get_connection()
    cursor = conn.cursor()

    # Always ensure orders table is seeded with tracking records
    seed_orders_data(cursor, force_reload=force_reload)

    cursor.execute("SELECT COUNT(*) as count FROM products")
    count = cursor.fetchone()["count"]

    if count > 0 and not force_reload:
        conn.commit()
        conn.close()
        return count

    if not os.path.exists(json_path):
        conn.close()
        return 0

    if force_reload:
        cursor.execute("DELETE FROM qa")
        cursor.execute("DELETE FROM reviews")
        cursor.execute("DELETE FROM cart")
        cursor.execute("DELETE FROM products")

    with open(json_path, "r", encoding="utf-8") as f:
        products = json.load(f)

    for p in products:
        cursor.execute("""
        INSERT OR REPLACE INTO products (
            id, name, brand, category, price, rating, review_count, stock, sku,
            image_url, description, key_specs_json, features_json, pros_json, cons_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            p["id"],
            p["name"],
            p["brand"],
            p["category"],
            float(p["price"]),
            float(p["rating"]),
            int(p["review_count"]),
            int(p["stock"]),
            p.get("sku", ""),
            p.get("image_url", "https://images.unsplash.com/photo-1504148455328-c376907d081c?auto=format&fit=crop&w=600&q=80"),
            p["description"],
            json.dumps(p.get("key_specs", {})),
            json.dumps(p.get("features", [])),
            json.dumps(p.get("pros", [])),
            json.dumps(p.get("cons", []))
        ))

        # Reviews
        for r in p.get("reviews", []):
            cursor.execute("""
            INSERT INTO reviews (product_id, author, rating, verified, date, title, comment)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                p["id"],
                r.get("author", "Verified Contractor"),
                int(r.get("rating", 5)),
                1 if r.get("verified", True) else 0,
                r.get("date", ""),
                r.get("title", ""),
                r.get("comment", "")
            ))

        # QA
        for qa in p.get("qa", []):
            cursor.execute("""
            INSERT INTO qa (product_id, question, answer)
            VALUES (?, ?, ?)
            """, (
                p["id"],
                qa.get("q", ""),
                qa.get("a", "")
            ))

    conn.commit()
    cursor.execute("SELECT COUNT(*) as count FROM products")
    total = cursor.fetchone()["count"]
    conn.close()
    return total


def row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    if not row:
        return {}
    d = dict(row)
    if "key_specs_json" in d:
        try:
            d["key_specs"] = json.loads(d.pop("key_specs_json") or "{}")
        except Exception:
            d["key_specs"] = {}
    if "features_json" in d:
        try:
            d["features"] = json.loads(d.pop("features_json") or "[]")
        except Exception:
            d["features"] = []
    if "pros_json" in d:
        try:
            d["pros"] = json.loads(d.pop("pros_json") or "[]")
        except Exception:
            d["pros"] = []
    if "cons_json" in d:
        try:
            d["cons"] = json.loads(d.pop("cons_json") or "[]")
        except Exception:
            d["cons"] = []
    return d


def get_all_categories() -> List[str]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT category FROM products ORDER BY category ASC")
    rows = cursor.fetchall()
    conn.close()
    return [r["category"] for r in rows]


def get_all_brands() -> List[str]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT brand FROM products ORDER BY brand ASC")
    rows = cursor.fetchall()
    conn.close()
    return [r["brand"] for r in rows]


def get_product_by_id(product_id: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE id = ? OR LOWER(sku) = LOWER(?)", (product_id, product_id))
    row = cursor.fetchone()
    if not row:
        # Also try loose name match
        cursor.execute("SELECT * FROM products WHERE LOWER(name) LIKE LOWER(?) LIMIT 1", (f"%{product_id}%",))
        row = cursor.fetchone()

    if not row:
        conn.close()
        return None

    prod = row_to_dict(row)

    # Attach reviews and QA
    cursor.execute("SELECT * FROM reviews WHERE product_id = ?", (prod["id"],))
    prod["reviews"] = [dict(r) for r in cursor.fetchall()]

    cursor.execute("SELECT * FROM qa WHERE product_id = ?", (prod["id"],))
    prod["qa"] = [dict(q) for q in cursor.fetchall()]

    conn.close()
    return prod


def query_products(
    category: Optional[str] = None,
    brand: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_rating: Optional[float] = None,
    max_rating: Optional[float] = None,
    in_stock_only: bool = False,
    search_term: Optional[str] = None,
    review_sentiment: Optional[str] = None,
    include_reviews: bool = False,
    sort_by: str = "relevance",
    limit: int = 20
) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()

    conditions = []
    params = []

    if category and category.lower() != "all":
        conditions.append("LOWER(category) = LOWER(?)")
        params.append(category)

    if brand and brand.lower() != "all":
        conditions.append("LOWER(brand) = LOWER(?)")
        params.append(brand)

    if min_price is not None:
        conditions.append("price >= ?")
        params.append(min_price)

    if max_price is not None:
        conditions.append("price <= ?")
        params.append(max_price)

    if min_rating is not None:
        conditions.append("rating >= ?")
        params.append(min_rating)

    if max_rating is not None:
        conditions.append("rating <= ?")
        params.append(max_rating)

    if in_stock_only:
        conditions.append("stock > 0")

    if search_term:
        term = f"%{search_term.strip()}%"
        conditions.append("(LOWER(name) LIKE LOWER(?) OR LOWER(description) LIKE LOWER(?) OR LOWER(brand) LIKE LOWER(?) OR LOWER(sku) LIKE LOWER(?))")
        params.extend([term, term, term, term])

    if review_sentiment:
        sent_term = f"%{review_sentiment.strip().lower()}%"
        conditions.append("id IN (SELECT product_id FROM reviews WHERE LOWER(comment) LIKE ? OR LOWER(title) LIKE ?)")
        params.extend([sent_term, sent_term])

    where_clause = ""
    if conditions:
        where_clause = "WHERE " + " AND ".join(conditions)

    order_clause = "ORDER BY rating DESC, review_count DESC"
    if sort_by == "price_asc":
        order_clause = "ORDER BY price ASC"
    elif sort_by == "price_desc":
        order_clause = "ORDER BY price DESC"
    elif sort_by == "rating":
        order_clause = "ORDER BY rating DESC"

    query = f"SELECT * FROM products {where_clause} {order_clause} LIMIT ?"
    params.append(limit)

    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    products = []
    for r in rows:
        p = row_to_dict(r)
        if include_reviews:
            cursor.execute("SELECT * FROM reviews WHERE product_id = ? ORDER BY rating DESC", (p["id"],))
            p["reviews"] = [dict(rev) for rev in cursor.fetchall()]
        products.append(p)

    conn.close()
    return products



def get_product_reviews(product_id: str) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM reviews WHERE product_id = ? ORDER BY rating DESC", (product_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_products_full() -> List[Dict[str, Any]]:
    """Returns all products with their associated reviews and QA attached."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products ORDER BY id ASC")
    rows = cursor.fetchall()

    products = []
    for r in rows:
        prod = row_to_dict(r)
        cursor.execute("SELECT * FROM reviews WHERE product_id = ?", (prod["id"],))
        prod["reviews"] = [dict(rev) for rev in cursor.fetchall()]
        cursor.execute("SELECT * FROM qa WHERE product_id = ?", (prod["id"],))
        prod["qa"] = [dict(q) for q in cursor.fetchall()]
        products.append(prod)

    conn.close()
    return products




# Cart Management Functions
def add_to_cart(product_id: str, quantity: int = 1) -> Dict[str, Any]:
    prod = get_product_by_id(product_id)
    if not prod:
        return {"success": False, "message": f"Product '{product_id}' not found."}

    if prod["stock"] < quantity:
        return {"success": False, "message": f"Insufficient stock. Only {prod['stock']} available."}

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT quantity FROM cart WHERE product_id = ?", (prod["id"],))
    row = cursor.fetchone()

    if row:
        new_qty = row["quantity"] + quantity
        cursor.execute("UPDATE cart SET quantity = ? WHERE product_id = ?", (new_qty, prod["id"]))
    else:
        cursor.execute("INSERT INTO cart (product_id, quantity) VALUES (?, ?)", (prod["id"], quantity))

    conn.commit()
    conn.close()
    return {
        "success": True,
        "message": f"Added {quantity}x '{prod['name']}' to cart.",
        "product": prod
    }


def remove_from_cart(product_id: str) -> Dict[str, Any]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM cart WHERE product_id = ?", (product_id,))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    if affected > 0:
        return {"success": True, "message": f"Removed product {product_id} from cart."}
    return {"success": False, "message": f"Product {product_id} was not in cart."}


def get_cart_items() -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT c.product_id, c.quantity, c.added_at, p.name, p.brand, p.price, p.stock, p.sku
    FROM cart c
    JOIN products p ON c.product_id = p.id
    """)
    rows = cursor.fetchall()
    conn.close()

    items = []
    for r in rows:
        d = dict(r)
        d["item_total"] = round(d["price"] * d["quantity"], 2)
        items.append(d)
    return items


def clear_cart() -> Dict[str, Any]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM cart")
    conn.commit()
    conn.close()
    return {"success": True, "message": "Cart cleared."}


# ----------------- CHAT SESSION & MEMORY MANAGEMENT -----------------
def create_chat_session(session_id: Optional[str] = None, title: str = "New Consultation") -> str:
    """
    Creates a new recorded chat session with a persistent session ID and title.
    """
    init_db()
    if not session_id:
        session_id = f"sess_{uuid.uuid4().hex[:10]}"

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT OR REPLACE INTO chat_sessions (id, title, created_at, updated_at)
    VALUES (?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
    """, (session_id, title))
    conn.commit()
    conn.close()
    return session_id


def save_chat_message(session_id: str, role: str, content: str):
    """
    Persists a chat message (user or assistant) to the specified session.
    Also updates the session's updated_at timestamp.
    """
    init_db()
    conn = get_connection()
    cursor = conn.cursor()

    # Ensure session exists
    cursor.execute("SELECT id FROM chat_sessions WHERE id = ?", (session_id,))
    if not cursor.fetchone():
        cursor.execute("INSERT INTO chat_sessions (id, title) VALUES (?, ?)", (session_id, "New Consultation"))

    cursor.execute("""
    INSERT INTO chat_messages (session_id, role, content)
    VALUES (?, ?, ?)
    """, (session_id, role, content))

    cursor.execute("""
    UPDATE chat_sessions
    SET updated_at = CURRENT_TIMESTAMP
    WHERE id = ?
    """, (session_id,))

    conn.commit()
    conn.close()


def get_chat_sessions() -> List[Dict[str, Any]]:
    """
    Returns all recorded chat sessions, ordered by most recently active first.
    """
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT s.id, s.title, s.created_at, s.updated_at, COUNT(m.id) as message_count
    FROM chat_sessions s
    LEFT JOIN chat_messages m ON s.id = m.session_id
    GROUP BY s.id
    ORDER BY s.updated_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_session_messages(session_id: str) -> List[Dict[str, str]]:
    """
    Retrieves all messages for a specific session in chronological order.
    """
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT role, content, created_at
    FROM chat_messages
    WHERE session_id = ?
    ORDER BY id ASC
    """, (session_id,))
    rows = cursor.fetchall()
    conn.close()
    return [{"role": r["role"], "content": r["content"]} for r in rows]


def update_session_title(session_id: str, title: str):
    """
    Updates the human-readable title of a chat session.
    """
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE chat_sessions
    SET title = ?, updated_at = CURRENT_TIMESTAMP
    WHERE id = ?
    """, (title.strip(), session_id))
    conn.commit()
    conn.close()


def delete_chat_session(session_id: str) -> bool:
    """
    Deletes a chat session and all its associated messages.
    """
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM chat_messages WHERE session_id = ?", (session_id,))
    cursor.execute("DELETE FROM chat_sessions WHERE id = ?", (session_id,))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0


def clear_all_chat_sessions():
    """
    Clears all saved chat sessions and messages.
    """
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM chat_messages")
    cursor.execute("DELETE FROM chat_sessions")
    conn.commit()
    conn.close()


def get_past_sessions_summary(exclude_session_id: Optional[str] = None, limit: int = 3) -> str:
    """
    Builds a concise summary of the user's prior conversations so the bot
    remembers the chat topics, products asked about, and recommendations made.
    """
    init_db()
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT id, title, updated_at
    FROM chat_sessions
    WHERE id != ?
    ORDER BY updated_at DESC
    LIMIT ?
    """
    cursor.execute(query, (exclude_session_id or "", limit))
    sessions = cursor.fetchall()

    if not sessions:
        conn.close()
        return ""

    summaries = []
    for s in sessions:
        cursor.execute("""
        SELECT role, content
        FROM chat_messages
        WHERE session_id = ? AND role = 'user'
        ORDER BY id ASC
        LIMIT 2
        """, (s["id"],))
        user_queries = [r["content"] for r in cursor.fetchall()]
        if user_queries:
            q_text = " | ".join([q[:60] for q in user_queries])
            summaries.append(f"- Session '{s['title']}': User discussed '{q_text}'")

    conn.close()
    if not summaries:
        return ""
    return "User's recent prior conversation history:\n" + "\n".join(summaries)


# ----------------- ORDER TRACKING MANAGEMENT -----------------
def get_order_by_id(order_id: str) -> Optional[Dict[str, Any]]:
    """
    Retrieves full order tracking information by Order ID or Tracking Number.
    Supports loose/case-insensitive matching (e.g. '8821' or 'ORD-8821').
    """
    init_db()
    conn = get_connection()
    cursor = conn.cursor()

    clean_id = order_id.strip()
    cursor.execute("""
    SELECT * FROM orders
    WHERE LOWER(order_id) = LOWER(?)
       OR LOWER(tracking_number) = LOWER(?)
       OR LOWER(order_id) LIKE LOWER(?)
    LIMIT 1
    """, (clean_id, clean_id, f"%{clean_id}%"))
    row = cursor.fetchone()
    conn.close()

    if not row:
        return None

    d = dict(row)
    try:
        d["items"] = json.loads(d.pop("items_json") or "[]")
    except Exception:
        d["items"] = []
    try:
        d["timeline"] = json.loads(d.pop("timeline_json") or "[]")
    except Exception:
        d["timeline"] = []

    return d


def get_all_orders(limit: int = 20) -> List[Dict[str, Any]]:
    """
    Retrieves the most recent customer orders with decoded items and timelines.
    """
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders ORDER BY created_at DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()

    orders = []
    for r in rows:
        d = dict(r)
        try:
            d["items"] = json.loads(d.pop("items_json") or "[]")
        except Exception:
            d["items"] = []
        try:
            d["timeline"] = json.loads(d.pop("timeline_json") or "[]")
        except Exception:
            d["timeline"] = []
        orders.append(d)
    return orders


def create_order(
    items: List[Dict[str, Any]],
    customer_name: str = "Jobsite Contractor",
    destination: str = "Jobsite Delivery - Gate 1",
    status: str = "Preparing for Jobsite Pickup"
) -> Dict[str, Any]:
    """
    Creates a new trackable order from checkout cart items.
    """
    init_db()
    order_id = f"ORD-{uuid.uuid4().hex[:4].upper()}"
    tracking_number = f"PB-TRK-{uuid.uuid4().hex[:6].upper()}"

    subtotal = sum(float(i.get("price", 0)) * int(i.get("quantity", 1)) for i in items)
    tax = round(subtotal * 0.08, 2)
    total = round(subtotal + tax, 2)

    now_str = "Just now"
    timeline = [
        {
            "timestamp": now_str,
            "status": "Order Placed",
            "location": "ProBuild Supply Store #104",
            "note": "Jobsite order received and queued for staging."
        }
    ]

    clean_items = []
    for i in items:
        clean_items.append({
            "product_id": i.get("product_id") or i.get("id", "PROD-GEN"),
            "name": i.get("name", "Contractor Item"),
            "quantity": int(i.get("quantity", 1)),
            "price": float(i.get("price", 0.0))
        })

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO orders (
        order_id, customer_name, status, carrier, tracking_number, destination,
        estimated_delivery, subtotal, tax, total, items_json, timeline_json
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        order_id,
        customer_name,
        status,
        "ProBuild Dedicated Fleet",
        tracking_number,
        destination,
        "Today by 4:00 PM (Same-Day Express)",
        subtotal,
        tax,
        total,
        json.dumps(clean_items),
        json.dumps(timeline)
    ))
    conn.commit()
    conn.close()

    return {
        "order_id": order_id,
        "customer_name": customer_name,
        "status": status,
        "carrier": "ProBuild Dedicated Fleet",
        "tracking_number": tracking_number,
        "destination": destination,
        "estimated_delivery": "Today by 4:00 PM (Same-Day Express)",
        "subtotal": subtotal,
        "tax": tax,
        "total": total,
        "items": clean_items,
        "timeline": timeline
    }


def update_order_status(order_id: str, new_status: str, milestone_note: Optional[str] = None) -> bool:
    """
    Updates the status of an existing order and appends an entry to its timeline.
    """
    ord_data = get_order_by_id(order_id)
    if not ord_data:
        return False

    timeline = ord_data.get("timeline", [])
    timeline.append({
        "timestamp": "Updated status",
        "status": new_status,
        "location": "ProBuild Distribution Hub",
        "note": milestone_note or f"Order transitioned to {new_status}"
    })

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE orders
    SET status = ?, timeline_json = ?, updated_at = CURRENT_TIMESTAMP
    WHERE order_id = ?
    """, (new_status, json.dumps(timeline), ord_data["order_id"]))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0


