import json
from typing import Optional, List, Dict, Any
from db.database import (
    query_products,
    get_product_by_id,
    get_product_reviews,
    add_to_cart,
    remove_from_cart,
    get_cart_items,
    clear_cart,
    get_order_by_id,
    get_all_orders
)
from db.vector_store import get_vector_store


def filter_products_by_reviews_and_price_tool(
    query: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_rating: Optional[float] = None,
    max_rating: Optional[float] = None,
    sentiment: Optional[str] = None,
    category: Optional[str] = None,
    limit: int = 4
) -> str:
    """
    Search and retrieve construction products filtered by price range, star rating thresholds,
    and customer review sentiment or specific feedback topics (e.g. 'easy to use', 'no smell', 'concrete dust', 'battery life').
    Returns products and extracts quotes/insights from verified contractor reviews.
    """
    vector_store = get_vector_store()

    # Step 1: SQL filter with rating and price bounds
    products = query_products(
        category=category,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        max_rating=max_rating,
        search_term=query,
        include_reviews=True,
        limit=15
    )

    # If no SQL matches and query is rich, fall back to vector search then filter
    if not products and query:
        candidates = vector_store.search_products(query, limit=10)
        for p in candidates:
            if min_price is not None and p["price"] < min_price:
                continue
            if max_price is not None and p["price"] > max_price:
                continue
            if min_rating is not None and p["rating"] < min_rating:
                continue
            if max_rating is not None and p["rating"] > max_rating:
                continue
            if category and category.lower() != "all" and p["category"].lower() != category.lower():
                continue
            p_full = get_product_by_id(p["id"])
            if p_full:
                products.append(p_full)

    if not products:
        constraints = []
        if query: constraints.append(f"query: '{query}'")
        if min_price is not None: constraints.append(f"min price: ${min_price}")
        if max_price is not None: constraints.append(f"max price: ${max_price}")
        if min_rating is not None: constraints.append(f"rating >= {min_rating}★")
        if max_rating is not None: constraints.append(f"rating <= {max_rating}★")
        if category: constraints.append(f"category: {category}")
        return f"No construction products found matching the criteria ({', '.join(constraints)})."

    output = []
    header_parts = []
    if query: header_parts.append(f"'{query}'")
    if min_price is not None or max_price is not None:
        p_str = f"${min_price or 0} - ${max_price or 'Any'}"
        header_parts.append(f"Price: {p_str}")
    if min_rating is not None:
        header_parts.append(f"Rating: {min_rating}+★")
    if sentiment:
        header_parts.append(f"Review sentiment focus: '{sentiment}'")

    output.append(f"### Found {len(products[:limit])} Product(s) Matching Criteria ({', '.join(header_parts)}):\n")

    for p in products[:limit]:
        reviews = p.get("reviews", [])
        matched_review_snippets = []

        if sentiment:
            # Search relevant review snippets using vector store or keywords
            relevant_revs = vector_store.search_reviews(query=sentiment, product_id=p["id"], limit=2)
            for r in relevant_revs:
                matched_review_snippets.append(f"  > *\"{r.get('comment') or r.get('text')}\"* — **{r.get('author', 'Contractor')}** ({r.get('rating', 5)}★)")
        
        # If no specific sentiment or no matches, pull top verified reviews
        if not matched_review_snippets and reviews:
            for r in reviews[:2]:
                matched_review_snippets.append(f"  > *\"{r.get('title')}: {r.get('comment')}\"* — **{r.get('author')}** ({r.get('rating')}★)")

        review_display = "\n".join(matched_review_snippets) if matched_review_snippets else "  > *No detailed review text available.*"

        output.append(
            f"**[{p['id']}] {p['name']}**\n"
            f"- **Price**: ${p['price']:.2f} | **Brand**: {p['brand']} | **In Stock**: {p['stock']} units\n"
            f"- **Rating Score**: ⭐ **{p['rating']} / 5.0** ({p['review_count']} verified contractor reviews)\n"
            f"- **Category**: {p['category']}\n"
            f"- **Contractor Review Sentiment**:\n{review_display}\n"
        )

    return "\n".join(output)


def search_catalog_tool(
    query: str,
    category: Optional[str] = None,
    max_price: Optional[float] = None,
    min_rating: Optional[float] = None,
    in_stock_only: bool = False,
    limit: int = 4
) -> str:
    """
    Search construction products by keywords, intent, category, price range, or rating.
    Combines semantic search with store inventory filters.
    """
    vector_store = get_vector_store()

    # If query is rich/semantic, retrieve candidates from vector store
    semantic_matches = vector_store.search_products(query, limit=8)

    # Also retrieve SQL structured filtered matches
    sql_matches = query_products(
        category=category,
        max_price=max_price,
        min_rating=min_rating,
        in_stock_only=in_stock_only,
        search_term=query,
        limit=8
    )

    # Merge unique products
    seen_ids = set()
    combined = []

    # First add SQL matches that match filters
    for p in sql_matches:
        if p["id"] not in seen_ids:
            seen_ids.add(p["id"])
            combined.append(p)

    # Add semantic matches that pass basic filters
    for p in semantic_matches:
        if p["id"] not in seen_ids:
            if max_price is not None and p["price"] > max_price:
                continue
            if min_rating is not None and p["rating"] < min_rating:
                continue
            if in_stock_only and p["stock"] <= 0:
                continue
            if category and category.lower() != "all" and p["category"].lower() != category.lower():
                continue
            seen_ids.add(p["id"])
            combined.append(p)

    results = combined[:limit]

    if not results:
        return f"No construction products matched query: '{query}' with the specified filters."

    output = [f"Found {len(results)} matching construction products:"]
    for p in results:
        stock_status = f"{p['stock']} in stock" if p['stock'] > 0 else "OUT OF STOCK"
        specs = ", ".join([f"{k}: {v}" for k, v in list(p.get("key_specs", {}).items())[:3]])
        output.append(
            f"- [{p['id']}] **{p['name']}** (${p['price']:.2f}) | Brand: {p['brand']} | Rating: {p['rating']}★ ({p['review_count']} reviews) | {stock_status}\n"
            f"  Category: {p['category']} | Key Specs: {specs}\n"
            f"  Description: {p['description']}"
        )

    return "\n\n".join(output)


def get_product_details_tool(product_id_or_name: str) -> str:
    """
    Retrieve full contractor specifications, features, pros & cons, warranty, and stock status for a specific product.
    """
    prod = get_product_by_id(product_id_or_name)
    if not prod:
        return f"Product '{product_id_or_name}' was not found in the catalog. Check the product ID or name."

    specs_formatted = "\n".join([f"  - **{k}**: {v}" for k, v in prod.get("key_specs", {}).items()])
    features_formatted = "\n".join([f"  - {f}" for f in prod.get("features", [])])
    pros_formatted = "\n".join([f"  - [Pro] {p}" for p in prod.get("pros", [])])
    cons_formatted = "\n".join([f"  - [Con] {c}" for c in prod.get("cons", [])])

    stock_msg = f"In Stock ({prod['stock']} units ready for same-day jobsite delivery/pickup)" if prod['stock'] > 0 else "Currently Out of Stock"

    return (
        f"### Product Details: {prod['name']} (ID: {prod['id']})\n"
        f"- **Brand**: {prod['brand']} | **SKU**: {prod.get('sku', 'N/A')}\n"
        f"- **Category**: {prod['category']}\n"
        f"- **Price**: ${prod['price']:.2f}\n"
        f"- **Contractor Rating**: {prod['rating']} / 5.0 ({prod['review_count']} verified reviews)\n"
        f"- **Availability**: {stock_msg}\n\n"
        f"**Overview:**\n{prod['description']}\n\n"
        f"**Technical Specifications:**\n{specs_formatted}\n\n"
        f"**Key Features:**\n{features_formatted}\n\n"
        f"**Contractor Insights & Tradeoffs:**\n{pros_formatted}\n{cons_formatted}"
    )


def ask_product_reviews_tool(product_id_or_name: str, question_or_topic: str) -> str:
    """
    E-commerce assistant review analysis: answers questions about real-world jobsite performance, durability,
    battery life, material compatibility, or ease-of-use based on verified buyer reviews and official Q&A.
    """
    prod = get_product_by_id(product_id_or_name)
    if not prod:
        return f"Could not locate product '{product_id_or_name}' to check reviews."

    vector_store = get_vector_store()
    relevant_reviews = vector_store.search_reviews(query=question_or_topic, product_id=prod["id"], limit=3)
    relevant_qa = vector_store.search_qa(query=question_or_topic, product_id=prod["id"], limit=2)

    output = [
        f"### Contractor Reviews & Q&A Analysis for {prod['name']} regarding: '{question_or_topic}'",
        f"**Overall Sentiment**: {prod['rating']}★ based on {prod['review_count']} customer ratings."
    ]

    if relevant_qa:
        output.append("\n**Verified Technical Q&A:**")
        for item in relevant_qa:
            output.append(f"- **Q: {item.get('question')}**\n  **A:** {item.get('answer')}")

    if relevant_reviews:
        output.append("\n**Jobsite Feedback from Verified Buyers:**")
        for r in relevant_reviews:
            author = r.get("author", "Verified Contractor")
            rating = r.get("rating", 5)
            title = r.get("title", "")
            comment = r.get("comment") or r.get("text", "")
            output.append(f"- **{author}** ({rating}★ - \"{title}\"):\n  \"{comment}\"")
    else:
        # Fallback to default reviews if semantic didn't yield specific matches
        all_revs = prod.get("reviews", [])
        if all_revs:
            output.append("\n**Recent Contractor Reviews:**")
            for r in all_revs[:2]:
                output.append(f"- **{r.get('author')}** ({r.get('rating')}★ - \"{r.get('title')}\"):\n  \"{r.get('comment')}\"")

    return "\n".join(output)


def compare_products_tool(product_id_1: str, product_id_2: str) -> str:
    """
    Compares two construction products side-by-side on price, technical specifications,
    strengths, weaknesses, and recommended jobsite applications.
    """
    p1 = get_product_by_id(product_id_1)
    p2 = get_product_by_id(product_id_2)

    if not p1:
        return f"Could not find first product '{product_id_1}' to compare."
    if not p2:
        return f"Could not find second product '{product_id_2}' to compare."

    # Align specs
    all_spec_keys = list(dict.fromkeys(list(p1.get("key_specs", {}).keys()) + list(p2.get("key_specs", {}).keys())))

    spec_comparison = []
    for k in all_spec_keys[:6]:
        v1 = p1.get("key_specs", {}).get(k, "N/A")
        v2 = p2.get("key_specs", {}).get(k, "N/A")
        spec_comparison.append(f"| **{k}** | {v1} | {v2} |")

    table = (
        f"| Feature | {p1['name']} | {p2['name']} |\n"
        f"|---|---|---|\n"
        f"| **Brand** | {p1['brand']} | {p2['brand']} |\n"
        f"| **Price** | ${p1['price']:.2f} | ${p2['price']:.2f} |\n"
        f"| **Rating** | {p1['rating']}★ ({p1['review_count']} reviews) | {p2['rating']}★ ({p2['review_count']} reviews) |\n"
        f"| **Stock** | {p1['stock']} units | {p2['stock']} units |\n"
        + "\n".join(spec_comparison)
    )

    pros_1 = ", ".join(p1.get("pros", ["Reliable performance"])[:2])
    pros_2 = ", ".join(p2.get("pros", ["Reliable performance"])[:2])

    cons_1 = ", ".join(p1.get("cons", ["None notable"])[:1])
    cons_2 = ", ".join(p2.get("cons", ["None notable"])[:1])

    summary = (
        f"### Side-by-Side Comparison: {p1['name']} vs {p2['name']}\n\n"
        f"{table}\n\n"
        f"**Summary Analysis:**\n"
        f"- **{p1['name']}**: Key strengths include {pros_1}. Tradeoff: {cons_1}.\n"
        f"- **{p2['name']}**: Key strengths include {pros_2}. Tradeoff: {cons_2}.\n"
    )
    return summary


def manage_cart_tool(action: str, product_id: Optional[str] = None, quantity: int = 1) -> str:
    """
    Manage the customer's shopping cart. Actions: 'add', 'remove', 'view', 'clear'.
    """
    action = action.lower().strip()
    if action == "add":
        if not product_id:
            return "Please specify a product ID or name to add to cart."
        res = add_to_cart(product_id, quantity)
        if res["success"]:
            items = get_cart_items()
            subtotal = sum(i["item_total"] for i in items)
            return f"Successfully added {quantity}x of '{res['product']['name']}' to cart. Total items in cart: {len(items)}, Subtotal: ${subtotal:.2f}."
        else:
            return f"Failed to add to cart: {res['message']}"

    elif action == "remove":
        if not product_id:
            return "Please provide a product ID to remove from cart."
        res = remove_from_cart(product_id)
        return res["message"]

    elif action == "view":
        items = get_cart_items()
        if not items:
            return "Your shopping cart is currently empty."
        lines = ["### Current Shopping Cart:"]
        subtotal = 0.0
        for i in items:
            lines.append(f"- **{i['name']}** (SKU: {i['sku']}): {i['quantity']}x @ ${i['price']:.2f} = ${i['item_total']:.2f}")
            subtotal += i["item_total"]
        tax = subtotal * 0.08
        total = subtotal + tax
        lines.append(f"\n**Subtotal**: ${subtotal:.2f} | **Est. Tax (8%)**: ${tax:.2f} | **Order Total**: ${total:.2f}")
        return "\n".join(lines)

    elif action == "clear":
        clear_cart()
        return "Shopping cart has been cleared."

    else:
        return f"Unknown cart action '{action}'. Valid actions are: add, remove, view, clear."


def track_order_tool(order_id_or_tracking: str) -> str:
    """
    Track a contractor delivery or will-call order by Order ID (e.g. 'ORD-8821') or Tracking Number.
    Returns current fulfillment status, carrier, destination, estimated delivery time, items, and milestone timeline.
    """
    if not order_id_or_tracking or not order_id_or_tracking.strip():
        # List recent orders
        recent = get_all_orders(limit=4)
        if not recent:
            return "No orders found in the database. Please specify an order ID (e.g. 'ORD-8821')."
        lines = ["Please provide an Order ID or Tracking Number. Here are recent active orders:"]
        for o in recent:
            lines.append(f"- **{o['order_id']}**: {o['status']} ({o['carrier']}) -> {o['destination']}")
        return "\n".join(lines)

    ord_data = get_order_by_id(order_id_or_tracking)
    if not ord_data:
        recent = get_all_orders(limit=3)
        sample_ids = ", ".join([f"'{o['order_id']}'" for o in recent]) if recent else "'ORD-8821', 'ORD-9410'"
        return f"Order '{order_id_or_tracking}' was not found in the tracking system. Please verify your order number (e.g. {sample_ids})."

    # Status icon
    status_lower = ord_data["status"].lower()
    icon = "🚚"
    if "delivered" in status_lower:
        icon = "✅"
    elif "pickup" in status_lower:
        icon = "🏬"
    elif "out for delivery" in status_lower:
        icon = "⚡"

    # Format items
    item_lines = []
    for it in ord_data.get("items", []):
        item_lines.append(f"  - **{it.get('quantity', 1)}x** {it.get('name', 'Contractor Item')} (${it.get('price', 0):.2f} each)")
    items_block = "\n".join(item_lines) if item_lines else "  - Standard contractor supplies package"

    # Format timeline
    timeline_lines = []
    for t in ord_data.get("timeline", []):
        timeline_lines.append(f"  - **[{t.get('timestamp', 'Time')}]** `{t.get('status', '')}` @ {t.get('location', '')}: *{t.get('note', '')}*")
    timeline_block = "\n".join(timeline_lines) if timeline_lines else "  - Order registered in jobsite logistics system."

    return (
        f"### {icon} Order Tracking Details: {ord_data['order_id']}\n"
        f"- **Status**: **{ord_data['status']}**\n"
        f"- **Carrier**: {ord_data.get('carrier', 'ProBuild Logistics')} (Tracking #: `{ord_data.get('tracking_number', 'N/A')}`)\n"
        f"- **Destination**: {ord_data.get('destination', 'Jobsite')}\n"
        f"- **Estimated Delivery**: **{ord_data.get('estimated_delivery', 'Pending update')}**\n"
        f"- **Customer / Foreman**: {ord_data.get('customer_name', 'Verified Buyer')}\n"
        f"- **Order Total**: **${ord_data.get('total', 0.0):.2f}** (Subtotal: ${ord_data.get('subtotal', 0.0):.2f}, Tax: ${ord_data.get('tax', 0.0):.2f})\n\n"
        f"**Package Contents:**\n{items_block}\n\n"
        f"**Delivery Milestone History:**\n{timeline_block}"
    )
