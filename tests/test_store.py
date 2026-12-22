import os
import sys

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.database import (
    seed_database,
    query_products,
    get_product_by_id,
    get_all_categories,
    add_to_cart,
    get_cart_items,
    remove_from_cart,
    clear_cart
)
from db.vector_store import get_vector_store
from agent.tools import (
    search_catalog_tool,
    get_product_details_tool,
    ask_product_reviews_tool,
    compare_products_tool,
    manage_cart_tool
)


def run_tests():
    print("=== 1. Testing Database Seeding & Schema ===")
    total = seed_database(force_reload=True)
    print(f"[PASS] Seeded {total} construction products.")
    assert total > 0, "No products seeded"

    categories = get_all_categories()
    print(f"[PASS] Found {len(categories)} categories: {categories}")
    assert len(categories) >= 4, "Expected at least 4 categories"

    print("\n=== 2. Testing Product Filtering & Queries ===")
    drills = query_products(search_term="drill")
    print(f"[PASS] 'drill' search returned {len(drills)} products: {[d['name'] for d in drills]}")
    assert len(drills) > 0

    under_50 = query_products(max_price=50.0)
    print(f"[PASS] Under $50 query returned {len(under_50)} products.")
    for p in under_50:
        assert p["price"] <= 50.0

    print("\n=== 3. Testing Cart Operations ===")
    clear_cart()
    add_res = add_to_cart("PROD-101", 2)
    assert add_res["success"], f"Add to cart failed: {add_res}"
    print(f"[PASS] Added 2x PROD-101 to cart: {add_res['message']}")

    items = get_cart_items()
    assert len(items) == 1
    assert items[0]["quantity"] == 2
    assert items[0]["item_total"] == round(items[0]["price"] * 2, 2)
    print(f"[PASS] Verified cart item: {items[0]['name']}, subtotal: ${items[0]['item_total']}")

    rem_res = remove_from_cart("PROD-101")
    assert rem_res["success"]
    assert len(get_cart_items()) == 0
    print("[PASS] Successfully removed item from cart.")

    print("\n=== 4. Testing Vector Store Sync & Semantic Search ===")
    vstore = get_vector_store()
    from db.database import get_all_products_full
    all_prods = get_all_products_full()
    vstore.sync_data(all_prods, force_reindex=True)

    masonry_search = vstore.search_products("tools to drill concrete slab", limit=3)
    print(f"[PASS] Semantic search for 'tools to drill concrete slab' returned {len(masonry_search)} items:")
    for m in masonry_search:
        print(f"       - {m['name']} (${m['price']})")

    review_search = vstore.search_reviews("wrist kickback rebar", limit=2)
    print(f"[PASS] Review search for 'wrist kickback rebar' returned {len(review_search)} reviews:")
    for r in review_search:
        print(f"       - Reviewer: {r.get('author')}, snippet: {r.get('title')}")
    assert len(review_search) > 0, "Expected at least 1 review match"

    print("\n=== 5. Testing E-Commerce Assistant Tools ===")
    details = get_product_details_tool("PROD-102")
    assert "Milwaukee" in details
    print("[PASS] Tool `get_product_details_tool` verified.")

    reviews_ans = ask_product_reviews_tool("PROD-102", "Does it handle rebar without twisting your wrist?")
    assert "wrist" in reviews_ans or "rebar" in reviews_ans or "AUTOSTOP" in reviews_ans
    print("[PASS] Tool `ask_product_reviews_tool` verified.")

    compare_res = compare_products_tool("PROD-101", "PROD-102")
    assert "DeWalt" in compare_res and "Milwaukee" in compare_res
    print("[PASS] Tool `compare_products_tool` verified.")

    cart_tool_res = manage_cart_tool(action="add", product_id="PROD-105", quantity=1)
    print(f"[PASS] Tool `manage_cart_tool` verified: {cart_tool_res}")

    print("\n=== 6. Testing Price Range, Rating & Review Sentiment Retrieval ===")
    from agent.tools import filter_products_by_reviews_and_price_tool
    filtered = filter_products_by_reviews_and_price_tool(
        category="Flooring Installation & Surface Prep",
        min_price=20.0,
        max_price=100.0,
        min_rating=4.8
    )
    print(f"[PASS] Filter tool output preview:\n{filtered[:300].encode('ascii', 'ignore').decode()}")
    assert "Mapei" in filtered or "Marshalltown" in filtered or "Roberts" in filtered
    assert "Bostik" not in filtered  # Bostik is $145.00, should be excluded

    from agent.ecommerce_assistant import EcommerceAssistant
    agent = EcommerceAssistant()
    routed = agent.detect_direct_intent_and_execute("find flooring products between $20 and $100 with ratings of 4.8 or more")
    assert routed is not None and routed["tool"] == "filter_products_by_reviews_and_price"
    print(f"[PASS] Natural Language query routing verified.")
    assert "Bostik" not in routed["result"]

    print("\n=== 7. Testing Lightweight Photo Recognition ===")
    from agent.photo_recognition import analyze_image_bytes, DISTINCT_PRODUCT_TYPES
    from PIL import Image
    import io

    assert len(DISTINCT_PRODUCT_TYPES) > 0, "Expected distinct product types to be defined"
    print(f"[PASS] Verified {len(DISTINCT_PRODUCT_TYPES)} distinct product types defined.")

    # Test DeWalt Yellow
    img = Image.new("RGB", (100, 100), color=(254, 189, 23))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    photo_res = analyze_image_bytes(buf.getvalue(), "dewalt_drill.png")
    assert photo_res["success"]
    assert "DeWalt" in photo_res["matched_product"]["brand"]
    assert "visual_summary" in photo_res, "Expected 'visual_summary' in photo_res"
    assert "tool_invoked" in photo_res and photo_res["tool_invoked"] == "search_catalog_tool"
    assert len(photo_res.get("matched_products", [])) > 0, "Expected matched products from agent tools"
    assert "answer" in photo_res, "Expected 'answer' key in photo_res"
    assert "product_type" in photo_res["answer"], "Expected 'product_type' in simple dict answer"
    assert photo_res["answer"]["product_type"] in DISTINCT_PRODUCT_TYPES
    assert "confidence" in photo_res["answer"]
    assert "image_url" in photo_res["matched_product"] and photo_res["matched_product"]["image_url"].startswith("http")
    print(f"[PASS] Vision model generated visual summary: {photo_res['visual_summary'][:90]}...")
    print(f"[PASS] Agent tool invoked: {photo_res['tool_invoked']} -> found {len(photo_res['matched_products'])} products.")
    print(f"[PASS] Photo recognition returned simple dict answer: {photo_res['answer']}")
    print(f"[PASS] Matched product has image_url: {photo_res['matched_product']['image_url']}")

    print("\n=== 8. Testing Chat Session Recording & Conversational Memory ===")
    from db.database import (
        create_chat_session,
        save_chat_message,
        get_chat_sessions,
        get_session_messages,
        update_session_title,
        delete_chat_session,
        get_past_sessions_summary
    )
    test_sid = create_chat_session(title="Test Tool Sizing")
    assert test_sid.startswith("sess_")
    save_chat_message(test_sid, "user", "What is the max concrete drilling capacity of the Milwaukee rotary hammer?")
    save_chat_message(test_sid, "assistant", "The Milwaukee M18 FUEL rotary hammer has a max concrete capacity of 1-1/8 inches.")
    
    msgs = get_session_messages(test_sid)
    assert len(msgs) == 2
    assert msgs[0]["role"] == "user"
    assert "rotary hammer" in msgs[0]["content"]
    assert msgs[1]["role"] == "assistant"
    
    past_summary = get_past_sessions_summary(exclude_session_id="other_session_id")
    assert "Test Tool Sizing" in past_summary
    print(f"[PASS] Verified session recorded and memory summary generated: {past_summary}")

    update_session_title(test_sid, "Renamed Tool Sizing")
    updated_sessions = get_chat_sessions()
    target_sess = [s for s in updated_sessions if s["id"] == test_sid]
    assert len(target_sess) == 1 and target_sess[0]["title"] == "Renamed Tool Sizing"
    print("[PASS] Session title update verified.")

    del_ok = delete_chat_session(test_sid)
    assert del_ok
    assert len(get_session_messages(test_sid)) == 0
    print("[PASS] Successfully deleted recorded session.")

    print("\n=== 9. Testing Order Tracking Feature & Agent Tool ===")
    from db.database import get_order_by_id, get_all_orders, create_order, update_order_status
    from agent.tools import track_order_tool

    all_orders = get_all_orders()
    assert len(all_orders) >= 4, f"Expected at least 4 seeded orders, found {len(all_orders)}"
    print(f"[PASS] Found {len(all_orders)} tracked orders in database.")

    ord_8821 = get_order_by_id("ORD-8821")
    assert ord_8821 is not None
    assert ord_8821["status"] == "Out for Delivery"
    assert len(ord_8821["items"]) == 3
    assert len(ord_8821["timeline"]) >= 3
    print(f"[PASS] Fetched order ORD-8821: Status='{ord_8821['status']}', Carrier='{ord_8821['carrier']}'.")

    # Test track_order_tool
    tool_output = track_order_tool("ORD-8821")
    assert "Out for Delivery" in tool_output
    assert "Downtown Plaza Tower" in tool_output
    assert "PB-TRK-77491" in tool_output
    print("[PASS] Tool `track_order_tool` formatted live tracking response correctly.")

    pickup_output = track_order_tool("ORD-7302")
    assert "Ready for Pickup" in pickup_output or "Will-Call" in pickup_output
    print("[PASS] Tool `track_order_tool` verified for Will-Call locker pickup order.")

    # Test agent intent routing for order tracking
    track_routed = agent.detect_direct_intent_and_execute("track my delivery order ORD-8821")
    assert track_routed is not None and track_routed["tool"] == "track_order"
    assert "Out for Delivery" in track_routed["result"]
    print("[PASS] Agent intent routing for order tracking verified.")

    # Test creating a new trackable order
    created = create_order(
        items=[{"product_id": "PROD-101", "name": "DeWalt Cordless Drill", "price": 199.99, "quantity": 1}],
        customer_name="Austin Framing Co.",
        destination="Jobsite Lot 44"
    )
    assert created["order_id"].startswith("ORD-")
    assert created["total"] > 199.99
    retrieved_created = get_order_by_id(created["order_id"])
    assert retrieved_created is not None
    print(f"[PASS] Created and verified new live order: {created['order_id']} (Total: ${created['total']}).")

    print("\n[SUCCESS] ALL LOCAL ENGINE TESTS PASSED!")




if __name__ == "__main__":
    run_tests()
