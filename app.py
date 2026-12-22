import streamlit as st
import os
import sys

# Add root directory to python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db.database import (
    seed_database,
    query_products,
    get_all_products_full,
    get_all_categories,
    get_all_brands,
    get_product_by_id,
    add_to_cart,
    remove_from_cart,
    get_cart_items,
    clear_cart,
    create_chat_session,
    save_chat_message,
    get_chat_sessions,
    get_session_messages,
    delete_chat_session,
    update_session_title,
    clear_all_chat_sessions,
    get_past_sessions_summary,
    get_order_by_id,
    get_all_orders,
    create_order
)
from db.vector_store import get_vector_store
from agent.ecommerce_assistant import EcommerceAssistant
from agent.photo_recognition import analyze_image_bytes, DISTINCT_PRODUCT_TYPES
from agent.tools import track_order_tool

# Page configuration
st.set_page_config(
    page_title="ProBuild Supply | E-Commerce Assistant",
    page_icon="🔨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern e-commerce and assistant chat styling
st.markdown("""
<style>
    /* Global styles */
    .stApp {
        background-color: #0d1117;
        color: #e6edf3;
    }
    
    /* Header brand */
    .brand-header {
        background: linear-gradient(135deg, #1f2937 0%, #111827 100%);
        padding: 1.2rem 1.5rem;
        border-radius: 12px;
        border-left: 6px solid #f59e0b;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
    }
    .brand-title {
        font-size: 1.8rem;
        font-weight: 800;
        color: #f59e0b;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .brand-subtitle {
        color: #9ca3af;
        font-size: 0.95rem;
        margin-top: 0.2rem;
    }

    /* Product card */
    .product-card {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 1rem;
        transition: transform 0.15s ease, border-color 0.15s ease;
    }
    .product-card:hover {
        border-color: #f59e0b;
    }
    .badge-category {
        background-color: #1f2937;
        color: #93c5fd;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.75rem;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 0.4rem;
    }
    .badge-stock {
        background-color: #064e3b;
        color: #34d399;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .badge-out {
        background-color: #7f1d1d;
        color: #f87171;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .price-tag {
        font-size: 1.35rem;
        font-weight: 700;
        color: #38bdf8;
    }
    .rating-tag {
        color: #fbbf24;
        font-size: 0.85rem;
        font-weight: 600;
    }
    
    /* Assistant chat bubbles */
    .assistant-bubble-user {
        background-color: #1e293b;
        border-left: 3px solid #38bdf8;
        padding: 0.75rem 1rem;
        border-radius: 8px;
        margin-bottom: 0.75rem;
    }
    .assistant-bubble-assistant {
        background-color: #1c1917;
        border-left: 3px solid #f59e0b;
        padding: 0.75rem 1rem;
        border-radius: 8px;
        margin-bottom: 0.75rem;
    }
    .assistant-tool-pill {
        display: inline-block;
        background-color: #27272a;
        color: #e4e4e7;
        border: 1px solid #3f3f46;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 0.75rem;
        margin-bottom: 0.5rem;
    }
    .session-badge {
        display: inline-block;
        background-color: #1f2937;
        color: #fbbf24;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-bottom: 0.6rem;
    }
</style>
""", unsafe_allow_html=True)


# Initialize Session State & Database
if "initialized" not in st.session_state:
    total_seeded = seed_database()
    # Pre-sync vector store
    vstore = get_vector_store()
    products = get_all_products_full()
    vstore.sync_data(products)
    st.session_state.initialized = True
    st.session_state.total_products = total_seeded

if "ollama_host" not in st.session_state:
    st.session_state.ollama_host = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

if "ollama_model" not in st.session_state:
    st.session_state.ollama_model = os.getenv("OLLAMA_MODEL", "llama3.2")

if "vision_model" not in st.session_state:
    st.session_state.vision_model = os.getenv("VISION_MODEL", "gemma3:4b")

if "selected_product_id" not in st.session_state:
    st.session_state.selected_product_id = None

if "cart_version" not in st.session_state:
    st.session_state.cart_version = 0

# Persistent Chat Session management
existing_sessions = get_chat_sessions()
if "current_session_id" not in st.session_state or not st.session_state.current_session_id:
    if existing_sessions:
        st.session_state.current_session_id = existing_sessions[0]["id"]
    else:
        st.session_state.current_session_id = create_chat_session(title="Contractor Consultation 1")

# Load recorded messages for current active session
saved_messages = get_session_messages(st.session_state.current_session_id)
if not saved_messages:
    default_greeting = (
        "👋 **Hi! I'm your e-commerce assistant at ProBuild Supply.**\n\n"
        "I can help with jobsite and purchasing questions:\n"
        "I can help you:\n"
        "- Find power tools, fasteners, PPE, or masonry supplies suited for your project.\n"
        "- Dig into **real contractor reviews** on jobsite durability, battery life, and specs.\n"
        "- Compare tools side-by-side.\n"
        "- Add items directly to your jobsite shopping cart.\n\n"
        "What can I help you build or spec today?"
    )
    st.session_state.messages = [{"role": "assistant", "content": default_greeting}]
    save_chat_message(st.session_state.current_session_id, "assistant", default_greeting)
else:
    st.session_state.messages = saved_messages

# Agent Instance
agent = EcommerceAssistant(
    ollama_base_url=st.session_state.ollama_host,
    model_name=st.session_state.ollama_model
)

# ----------------- SIDEBAR -----------------
with st.sidebar:
    st.markdown("### 🛒 Jobsite Cart")
    cart_items = get_cart_items()

    if not cart_items:
        st.info("Your cart is currently empty.")
    else:
        subtotal = 0.0
        for item in cart_items:
            subtotal += item["item_total"]
            col_ci1, col_ci2 = st.columns([3, 1])
            with col_ci1:
                st.markdown(f"**{item['name']}**")
                st.caption(f"{item['quantity']}x @ ${item['price']:.2f} = **${item['item_total']:.2f}**")
            with col_ci2:
                if st.button("✕", key=f"del_cart_{item['product_id']}", help="Remove from cart"):
                    remove_from_cart(item["product_id"])
                    st.session_state.cart_version += 1
                    st.rerun()

        st.divider()
        tax = subtotal * 0.08
        total = subtotal + tax
        st.markdown(f"**Subtotal:** ${subtotal:.2f}")
        st.markdown(f"**Est. Tax (8%):** ${tax:.2f}")
        st.markdown(f"### **Order Total: ${total:.2f}**")

        col_cb1, col_cb2 = st.columns(2)
        with col_cb1:
            if st.button("Clear Cart", use_container_width=True):
                clear_cart()
                st.session_state.cart_version += 1
                st.rerun()
        with col_cb2:
            if st.button("Checkout ➔", type="primary", use_container_width=True):
                new_ord = create_order(cart_items, customer_name="Jobsite Contractor")
                st.success(f"🎉 Order **{new_ord['order_id']}** submitted! Tracking: `{new_ord['tracking_number']}`")
                clear_cart()
                st.session_state.cart_version += 1
                order_msg = f"I just placed order {new_ord['order_id']} for {len(new_ord['items'])} item(s) totaling ${new_ord['total']:.2f}. What is the current tracking status and delivery ETA?"
                st.session_state.messages.append({"role": "user", "content": order_msg})
                save_chat_message(st.session_state.current_session_id, "user", order_msg)
                st.rerun()

    st.divider()

    # ----------------- ORDER TRACKING -----------------
    st.markdown("### 🚚 Order Tracking")
    recent_orders = get_all_orders(limit=4)
    opts = ["Select a recent order..."] + [f"{o['order_id']} ({o['status']})" for o in recent_orders]
    quick_choice = st.selectbox("Quick Order Lookup", options=opts, index=0, help="Check real-time status of jobsite deliveries & will-call pickups")
    
    col_t1, col_t2 = st.columns([2, 1])
    with col_t1:
        custom_trk = st.text_input("Enter Order #", placeholder="e.g. ORD-8821", label_visibility="collapsed")
    with col_t2:
        btn_track = st.button("Track", use_container_width=True)

    lookup_target = custom_trk.strip()
    if not lookup_target and quick_choice != "Select a recent order...":
        lookup_target = quick_choice.split()[0]

    if (btn_track or custom_trk) and lookup_target:
        st.session_state.messages.append({"role": "user", "content": f"Track my order {lookup_target}"})
        save_chat_message(st.session_state.current_session_id, "user", f"Track my order {lookup_target}")
        st.rerun()

    st.divider()

    # ----------------- CHAT SESSION RECORDER & HISTORY -----------------
    st.markdown("### 💬 Recorded Chat Sessions")
    all_sessions = get_chat_sessions()
    
    if all_sessions:
        sess_ids = [s["id"] for s in all_sessions]
        sess_map = {s["id"]: s for s in all_sessions}
        curr_idx = sess_ids.index(st.session_state.current_session_id) if st.session_state.current_session_id in sess_ids else 0

        selected_sid = st.selectbox(
            "Select Chat Session",
            options=sess_ids,
            index=curr_idx,
            format_func=lambda sid: f"{sess_map[sid]['title']} ({sess_map[sid]['message_count']} msgs)",
            help="Switch between recorded consultation sessions"
        )
        if selected_sid != st.session_state.current_session_id:
            st.session_state.current_session_id = selected_sid
            st.session_state.messages = get_session_messages(selected_sid)
            st.rerun()

    col_s1, col_s2 = st.columns(2)
    with col_s1:
        if st.button("➕ New Chat", use_container_width=True, help="Record a fresh consultation"):
            new_title = f"Consultation {len(all_sessions) + 1}"
            new_sid = create_chat_session(title=new_title)
            st.session_state.current_session_id = new_sid
            greeting = (
                "👋 **Hi! I'm your e-commerce assistant at ProBuild Supply.**\n\n"
                "Starting a new session! What project or supplies can I help you with?"
            )
            st.session_state.messages = [{"role": "assistant", "content": greeting}]
            save_chat_message(new_sid, "assistant", greeting)
            st.rerun()

    with col_s2:
        if st.button("🗑️ Delete Chat", use_container_width=True, help="Delete this recorded session"):
            delete_chat_session(st.session_state.current_session_id)
            remaining = get_chat_sessions()
            if remaining:
                st.session_state.current_session_id = remaining[0]["id"]
                st.session_state.messages = get_session_messages(remaining[0]["id"])
            else:
                new_sid = create_chat_session(title="Consultation 1")
                st.session_state.current_session_id = new_sid
                st.session_state.messages = []
            st.rerun()

    st.divider()

    # Ollama Agent Configuration
    st.markdown("### 🤖 E-Commerce Assistant (Ollama)")
    conn_info = agent.check_connection()

    if conn_info["connected"]:
        st.success("🟢 Ollama Connected")
        available_models = conn_info.get("models", [])
        if available_models:
            default_index = 0
            if st.session_state.ollama_model in available_models:
                default_index = available_models.index(st.session_state.ollama_model)
            selected_model = st.selectbox(
                "Active LLM Model",
                options=available_models,
                index=default_index,
                help="Text models available locally in your Ollama installation"
            )
            if selected_model != st.session_state.ollama_model:
                st.session_state.ollama_model = selected_model
                agent.update_config(st.session_state.ollama_host, selected_model)
        else:
            st.warning("Connected to Ollama, but no models found. Run `ollama pull llama3.2`.")
    else:
        st.error("🔴 Ollama Offline")
        st.caption(f"Host: `{st.session_state.ollama_host}`")
        st.caption("Start Ollama (`ollama serve`) to activate live streaming responses. In the meantime, the assistant uses local direct search mode.")

    # Vision Model Selection
    vision_options = ["gemma3:4b", "moondream", "llama3.2-vision", "llava:2b", "llava"]
    vision_idx = vision_options.index(st.session_state.vision_model) if st.session_state.vision_model in vision_options else 0
    selected_vis_model = st.selectbox(
        "Vision Model (Ollama Gemma 3 / Vision)",
        options=vision_options,
        index=vision_idx,
        help="Ollama vision model (e.g. gemma3:4b, moondream, or llama3.2-vision) used for image recognition"
    )
    if selected_vis_model != st.session_state.vision_model:
        st.session_state.vision_model = selected_vis_model

    with st.expander("⚙️ Connection Settings"):
        custom_host = st.text_input("Ollama Host URL", value=st.session_state.ollama_host)
        custom_model = st.text_input("LLM Model Name", value=st.session_state.ollama_model)
        custom_vision = st.text_input("Vision Model Name", value=st.session_state.vision_model)
        if st.button("Apply & Test"):
            st.session_state.ollama_host = custom_host
            st.session_state.ollama_model = custom_model
            st.session_state.vision_model = custom_vision
            agent.update_config(custom_host, custom_model)
            st.rerun()

    st.divider()
    st.caption("📦 **Database**: SQLite (`store.db`) with Session History + ChromaDB")
    st.caption(f"👁️ **Vision Taxonomy**: {len(DISTINCT_PRODUCT_TYPES)} Distinct Product Types")


# ----------------- MAIN STOREFRONT -----------------
st.markdown("""
<div class="brand-header">
    <div class="brand-title">🔨 PROBUILD SUPPLY</div>
    <div class="brand-subtitle">Commercial & Residential Contractor Supplies • E-Commerce Assistant</div>
</div>
""", unsafe_allow_html=True)

# Split view: Main Catalog (60%) vs E-Commerce Assistant (40%)
col_catalog, col_assistant = st.columns([3, 2], gap="large")

with col_catalog:
    st.subheader("📦 Product Catalog")

    # Visual Product Search Expander (Vision Model Summary -> Agent Tool Invocation)
    with st.expander(f"📸 Visual Product Search (Ollama Vision: {st.session_state.vision_model})"):
        st.caption(
            f"Upload a photo of a tool, cleaner, or material. The vision model (`{st.session_state.vision_model}`) "
            f"generates a technical visual summary and passes it to the e-commerce assistant, invoking catalog search tools to list matching products."
        )
        uploaded_file = st.file_uploader("Upload Product Image", type=["png", "jpg", "jpeg", "webp"], key="product_photo_uploader")
        
        if uploaded_file is not None:
            col_v1, col_v2 = st.columns([1, 2])
            with col_v1:
                st.image(uploaded_file, caption="Uploaded Image", use_container_width=True)
            
            with col_v2:
                with st.spinner(f"Analyzing photo with Vision Model ({st.session_state.vision_model}) & querying Agent tools..."):
                    vis_result = analyze_image_bytes(
                        uploaded_file.getvalue(),
                        filename=uploaded_file.name,
                        ollama_host=st.session_state.ollama_host,
                        model=st.session_state.vision_model
                    )
                
                if vis_result["success"]:
                    ans = vis_result["answer"]
                    matched = vis_result["matched_product"]
                    
                    # Show clearly whether Ollama vision model was used or fallback ran
                    engine = vis_result["visual_features"]["engine"]
                    model_used = vis_result.get("model_used", "")
                    if model_used and model_used != "local_vision_engine":
                        st.success(f"🟢 **Ollama Vision Active** — Model: `{model_used}` processed this image successfully.")
                    else:
                        st.warning(
                            f"🔴 **Ollama Vision offline** — the **local analysis engine** was used as fallback. "
                            f"Start Ollama and ensure `{st.session_state.vision_model}` is pulled to enable the full AI vision pipeline."
                        )
                    
                    st.info(f"👁️ **Vision Summary ({engine}):**\n\n_{vis_result['visual_summary']}_")
                    st.markdown(
                        f'<span class="assistant-tool-pill">🔧 Assistant invoked: <b>{vis_result["tool_invoked"]}</b></span>',
                        unsafe_allow_html=True
                    )
                    
                    st.success(f"🎯 **Identified Product Type:** `{ans['product_type']}`")
                    st.markdown(f"**Top Catalog Match:** **{matched['name']}** ({matched['brand']}) — **${matched['price']:.2f}**")
                    st.progress(int(ans["confidence"]), text=f"Confidence: {ans['confidence']}%")

                    col_act1, col_act2 = st.columns(2)
                    with col_act1:
                        if st.button("🤖 Discuss Photo with Assistant", key="ask_assistant_photo", use_container_width=True):
                            st.session_state.selected_product_id = matched["id"]
                            st.session_state.messages.append({"role": "user", "content": vis_result["agent_prompt"]})
                            save_chat_message(st.session_state.current_session_id, "user", vis_result["agent_prompt"])
                            st.rerun()
                    with col_act2:
                        if st.button("🛒 Add Matched Item to Cart", key="add_photo_cart", use_container_width=True):
                            add_to_cart(matched["id"], 1)
                            st.toast(f"Added {matched['name']} to cart!", icon="🛒")
                            st.session_state.cart_version += 1
                            st.rerun()

                    # List other matching products retrieved by the agent tool
                    if vis_result.get("matched_products"):
                        with st.expander("📦 View All Matching Products Retrieved by Agent Tool", expanded=False):
                            for mp in vis_result["matched_products"]:
                                col_mp1, col_mp2 = st.columns([1, 3])
                                with col_mp1:
                                    st.image(mp.get("image_url", "https://images.unsplash.com/photo-1504148455328-c376907d081c?auto=format&fit=crop&w=600&q=80"), width=80)
                                with col_mp2:
                                    st.markdown(f"**{mp['name']}** (${mp['price']:.2f})")
                                    st.caption(f"{mp['brand']} • {mp['rating']}★ ({mp['review_count']} reviews)")
                                    if st.button("Add to Cart", key=f"add_vis_{mp['id']}"):
                                        add_to_cart(mp["id"], 1)
                                        st.toast(f"Added {mp['name']} to cart!", icon="🛒")
                                        st.session_state.cart_version += 1
                                        st.rerun()

    # Filter Controls
    categories = ["All"] + get_all_categories()
    selected_cat = st.selectbox("Category", options=categories)

    col_f1, col_f2 = st.columns([2, 1])
    with col_f1:
        search_query = st.text_input("Search catalog (keyword, trade, or spec)", placeholder="e.g. mortar cleaner, self leveler, hepa vac, drill...")
    with col_f2:
        rating_filter_choice = st.selectbox("Min Rating", ["All Ratings", "4.0+ Stars", "4.5+ Stars", "4.8+ Stars"])

    min_rating_val = None
    if rating_filter_choice == "4.0+ Stars": min_rating_val = 4.0
    elif rating_filter_choice == "4.5+ Stars": min_rating_val = 4.5
    elif rating_filter_choice == "4.8+ Stars": min_rating_val = 4.8

    col_p1, col_p2, col_p3 = st.columns([1.5, 1.5, 1])
    with col_p1:
        max_price_filter = st.slider("Max Price ($)", min_value=10, max_value=600, value=600, step=10)
    with col_p2:
        sort_choice = st.selectbox("Sort By", ["Top Rated", "Price: Low to High", "Price: High to Low"])
    with col_p3:
        st.write("")
        st.write("")
        in_stock_only = st.checkbox("In Stock", value=False)

    sort_map = {
        "Top Rated": "rating",
        "Price: Low to High": "price_asc",
        "Price: High to Low": "price_desc"
    }

    # Query items
    products_list = query_products(
        category=None if selected_cat == "All" else selected_cat,
        max_price=float(max_price_filter),
        min_rating=min_rating_val,
        in_stock_only=in_stock_only,
        search_term=search_query if search_query else None,
        sort_by=sort_map[sort_choice],
        limit=25
    )

    st.caption(f"Showing **{len(products_list)}** matching contractor items")

    # Render Product Cards with Image Display
    for prod in products_list:
        stock_badge = f'<span class="badge-stock">In Stock ({prod["stock"]})</span>' if prod["stock"] > 0 else '<span class="badge-out">Out of Stock</span>'
        specs_snippet = " • ".join([f"{k}: {v}" for k, v in list(prod.get("key_specs", {}).items())[:2]])
        img_url = prod.get("image_url", "https://images.unsplash.com/photo-1504148455328-c376907d081c?auto=format&fit=crop&w=600&q=80")

        with st.container():
            st.markdown(f"""
            <div class="product-card">
                <div style="display: flex; gap: 16px; align-items: flex-start;">
                    <img src="{img_url}" 
                         alt="{prod['name']}" 
                         style="width: 130px; height: 130px; object-fit: cover; border-radius: 8px; flex-shrink: 0; border: 1px solid #30363d; background-color: #0d1117;" 
                         loading="lazy" />
                    <div style="flex-grow: 1;">
                        <div>
                            <span class="badge-category">{prod['category']}</span>
                            {stock_badge}
                        </div>
                        <div style="font-size: 1.12rem; font-weight: 700; margin-top: 0.3rem;">{prod['name']}</div>
                        <div style="color: #9ca3af; font-size: 0.82rem; margin-bottom: 0.3rem;">
                            Brand: <b>{prod['brand']}</b> | SKU: {prod.get('sku', 'N/A')}
                        </div>
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.4rem;">
                            <div class="price-tag">${prod['price']:.2f}</div>
                            <div class="rating-tag">★ {prod['rating']} ({prod['review_count']} reviews)</div>
                        </div>
                        <div style="font-size: 0.84rem; color: #cbd5e1; margin-bottom: 0.4rem;">
                            {prod['description'][:130]}...
                        </div>
                        <div style="font-size: 0.78rem; color: #94a3b8; font-style: italic;">
                            {specs_snippet}
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            col_btn1, col_btn2, col_btn3 = st.columns([1, 1.3, 1.2])
            with col_btn1:
                if st.button("🛒 Add", key=f"add_{prod['id']}", disabled=(prod["stock"] <= 0)):
                    res = add_to_cart(prod["id"], 1)
                    if res["success"]:
                        st.toast(f"Added {prod['name']} to cart!", icon="🛒")
                        st.session_state.cart_version += 1
                        st.rerun()

            with col_btn2:
                if st.button("🤖 Ask Assistant", key=f"ask_assistant_{prod['id']}"):
                    st.session_state.selected_product_id = prod["id"]
                    prompt_text = f"What do contractors say about the durability and real-world performance of the {prod['name']}?"
                    st.session_state.messages.append({"role": "user", "content": prompt_text})
                    save_chat_message(st.session_state.current_session_id, "user", prompt_text)
                    st.rerun()

            with col_btn3:
                with st.expander("🔍 Details & Photo"):
                    col_det1, col_det2 = st.columns([1, 2])
                    with col_det1:
                        st.image(img_url, caption=prod["name"], use_container_width=True)
                    with col_det2:
                        st.markdown(f"**Brand**: {prod['brand']} | **SKU**: {prod.get('sku', 'N/A')}")
                        st.markdown(f"**Price**: ${prod['price']:.2f} | **Category**: {prod['category']}")
                    
                    st.markdown(f"**Description**: {prod['description']}")
                    st.markdown("**Key Specs:**")
                    for k, v in prod.get("key_specs", {}).items():
                        st.markdown(f"- **{k}**: {v}")
                    st.markdown("**Pros:**")
                    for pr in prod.get("pros", []):
                        st.markdown(f"- ✅ {pr}")
                    st.markdown("**Cons / Watch Outs:**")
                    for co in prod.get("cons", []):
                        st.markdown(f"- ⚠️ {co}")
                    st.markdown("**Customer Reviews:**")
                    for rev in prod.get("reviews", []):
                        st.markdown(f"⭐ **{rev.get('rating')}/5** - *\"{rev.get('title')}\"* by {rev.get('author')}")
                        st.caption(f"\"{rev.get('comment')}\"")


# ----------------- E-COMMERCE ASSISTANT COLUMN -----------------
with col_assistant:
    # Active Session Indicator
    curr_title = "Active Consultation"
    for s in all_sessions:
        if s["id"] == st.session_state.current_session_id:
            curr_title = s["title"]
            break

    st.subheader("🤖 E-Commerce Assistant")
    st.markdown(f'<span class="session-badge">💾 Session: {curr_title}</span>', unsafe_allow_html=True)
    st.caption("Ask questions about tools, compare specs, check buyer reviews, or add to cart. Your session history is automatically saved!")

    # Suggested Prompts
    st.markdown("**Suggested Contractor Questions:**")
    prompt_cols = st.columns(2)
    suggested = [
        "Fetch cleaning materials with ratings of 4 or more",
        "Track jobsite delivery order ORD-8821",
        "Find flooring products between $20 and $100 rated 4.8+",
        "What do contractor reviews say about Ridgid HEPA vac dust extraction?",
        "Compare Mapei Self-Leveler vs VersaBond Tile Mortar",
        "Check status of will-call pickup ORD-7302",
        "Show my current cart & order total"
    ]

    for idx, prompt_text in enumerate(suggested):
        target_col = prompt_cols[idx % 2]
        with target_col:
            if st.button(prompt_text, key=f"sug_{idx}", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": prompt_text})
                save_chat_message(st.session_state.current_session_id, "user", prompt_text)
                st.rerun()

    st.divider()

    # Chat history display container
    chat_container = st.container(height=480)
    with chat_container:
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                with st.chat_message("user"):
                    st.markdown(msg["content"])
            else:
                with st.chat_message("assistant", avatar="🔨"):
                    st.markdown(msg["content"])

    # If last message was from user, generate an assistant response
    if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
        with chat_container:
            with st.chat_message("assistant", avatar="🔨"):
                status_placeholder = st.empty()
                response_placeholder = st.empty()
                full_response = ""

                stream_generator = agent.stream_chat(
                    messages=st.session_state.messages,
                    selected_product_id=st.session_state.selected_product_id,
                    session_id=st.session_state.current_session_id
                )

                for chunk in stream_generator:
                    if chunk["type"] == "tool_call":
                        status_placeholder.markdown(
                            f'<span class="assistant-tool-pill">🔧 Assistant invoked tool: <b>{chunk["tool"]}</b></span>',
                            unsafe_allow_html=True
                        )
                    elif chunk["type"] == "content":
                        full_response += chunk["delta"]
                        response_placeholder.markdown(full_response + "▌")

                response_placeholder.markdown(full_response)
                st.session_state.messages.append({"role": "assistant", "content": full_response})
                save_chat_message(st.session_state.current_session_id, "assistant", full_response)

    # User Chat Input
    user_input = st.chat_input("Ask the e-commerce assistant about products, specs, reviews, or your cart...")
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        save_chat_message(st.session_state.current_session_id, "user", user_input)
        
        # Auto-update session title if generic
        curr_sess = [s for s in get_chat_sessions() if s["id"] == st.session_state.current_session_id]
        if curr_sess and (curr_sess[0]["title"].startswith("Consultation") or curr_sess[0]["title"].startswith("Contractor Consultation")):
            clean_title = user_input.strip()[:32] + ("..." if len(user_input.strip()) > 32 else "")
            update_session_title(st.session_state.current_session_id, clean_title)

        st.rerun()
