import json
import os
import re
from typing import List, Dict, Any, Generator, Optional
try:
    from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, BaseMessage
except ImportError:
    class BaseMessage:
        def __init__(self, content): self.content = content
    class HumanMessage(BaseMessage): pass
    class AIMessage(BaseMessage): pass
    class SystemMessage(BaseMessage): pass

from agent.tools import (
    search_catalog_tool,
    get_product_details_tool,
    ask_product_reviews_tool,
    compare_products_tool,
    manage_cart_tool,
    filter_products_by_reviews_and_price_tool,
    track_order_tool
)
from db.database import get_product_by_id, query_products, get_past_sessions_summary

SYSTEM_PROMPT = """You are an expert e-commerce assistant for ProBuild Supply, a premier commercial and residential construction store.

Your role:
- Help contractors, tradespeople, builders, and DIYers find the exact power tools, fasteners, safety gear (PPE), measurement equipment, and building materials they need.
- Answer questions with deep jobsite and technical accuracy (voltage, PSI ratings, ANSI/OSHA certifications, battery platforms, and trade applications).
- Dig into real contractor reviews to explain real-world jobsite performance, durability, and practical tradeoffs.
- Provide objective side-by-side product comparisons to help buyers choose the right tool for their budget and project scale.
- Assist with adding items to their cart, managing orders, and tracking jobsite deliveries, dispatch status, and will-call pickup lockers.

Guidelines:
- Be direct, professional, friendly, and practical like a knowledgeable veteran foreman or supply shop manager.
- If a user asks whether a product can handle a specific job (e.g. drilling rebar or cutting masonry), check specs or reviews before answering.
- Mention product prices, stock availability, and key safety standards when relevant.
- When tracking orders, provide clear ETAs, carrier tracking numbers, and delivery milestone history.
- Keep recommendations focused and avoid fluff.
"""


class EcommerceAssistant:
    def __init__(self, ollama_base_url: str = "http://localhost:11434", model_name: str = "llama3.2"):
        self.ollama_base_url = ollama_base_url
        self.model_name = model_name
        self._llm = None
        self._tools = [
            search_catalog_tool,
            get_product_details_tool,
            ask_product_reviews_tool,
            compare_products_tool,
            manage_cart_tool,
            track_order_tool
        ]
        self._init_llm()

    def _init_llm(self):
        try:
            from langchain_ollama import ChatOllama
            self._llm = ChatOllama(
                base_url=self.ollama_base_url,
                model=self.model_name,
                temperature=0.2,
                timeout=60
            )
        except Exception:
            self._llm = None

    def update_config(self, base_url: str, model: str):
        self.ollama_base_url = base_url
        self.model_name = model
        self._init_llm()

    def check_connection(self) -> Dict[str, Any]:
        import requests
        try:
            resp = requests.get(f"{self.ollama_base_url}/api/tags", timeout=3)
            if resp.status_code == 200:
                models = [m["name"] for m in resp.json().get("models", [])]
                return {
                    "connected": True,
                    "models": models,
                    "message": f"Connected to Ollama at {self.ollama_base_url}"
                }
            return {
                "connected": False,
                "models": [],
                "message": f"Ollama returned HTTP status {resp.status_code}"
            }
        except Exception as e:
            return {
                "connected": False,
                "models": [],
                "message": f"Could not reach Ollama at {self.ollama_base_url}: {str(e)}"
            }

    def detect_direct_intent_and_execute(self, user_text: str) -> Optional[Dict[str, Any]]:
        """
        Fast heuristic routing for crisp e-commerce operations.
        Ensures immediate, reliable tool execution regardless of local LLM model size.
        """
        text_lower = user_text.lower().strip()

        # 1. Cart Management Intent
        if any(w in text_lower for w in ["view cart", "show cart", "what's in my cart", "my cart", "check cart"]):
            output = manage_cart_tool(action="view")
            return {"tool": "manage_cart", "action": "view", "result": output}

        if any(w in text_lower for w in ["clear cart", "empty cart", "delete cart"]):
            output = manage_cart_tool(action="clear")
            return {"tool": "manage_cart", "action": "clear", "result": output}

        add_cart_match = re.search(r"(?:add|put)\s+(.+?)\s+(?:to\s+cart|into\s+my\s+cart)", text_lower)
        if add_cart_match:
            item_query = add_cart_match.group(1).strip()
            # Find matching product
            products = query_products(search_term=item_query, limit=1)
            if products:
                output = manage_cart_tool(action="add", product_id=products[0]["id"], quantity=1)
                return {"tool": "manage_cart", "action": "add", "result": output}

        # 2. Order Tracking Intent (e.g. "track order ORD-8821", "track my delivery order ORD-8821", "where is my order", "order status ORD-9410")
        ord_pattern = re.search(r"\b(ord-[0-9a-z]+|pb-trk-[0-9a-z]+|flx-[0-9a-z\-]+|wc-[0-9a-z\-]+)\b", text_lower)
        is_tracking_intent = (
            any(w in text_lower for w in ["track", "tracking", "order status", "status of order", "status of my order", "where is my order", "where is order", "where's my order", "shipment"])
            or bool(ord_pattern and "ord" in text_lower)
        )
        if is_tracking_intent and (any(w in text_lower for w in ["order", "ord", "delivery", "pickup", "shipment", "package"]) or ord_pattern):
            order_id = ord_pattern.group(1).upper() if ord_pattern else ""
            if not order_id:
                num_match = re.search(r"\b[0-9]{4,6}\b", text_lower)
                if num_match:
                    order_id = f"ORD-{num_match.group(0)}"
            output = track_order_tool(order_id)
            return {"tool": "track_order", "order_id": order_id, "result": output}

        # 3. Vision Summary Product Match Intent (e.g. "I uploaded a photo. Visual summary: ... Please list matching products")
        if any(w in text_lower for w in ["visual summary:", "vision summary:", "vision analysis:", "uploaded a photo", "uploaded a product photo"]):
            clean_search = user_text
            for prefix in ["i uploaded a photo.", "i uploaded a product photo.", "visual summary:", "vision summary:", "vision analysis:", "please list matching products", "from the store catalog"]:
                clean_search = re.sub(re.escape(prefix), "", clean_search, flags=re.IGNORECASE)
            clean_search = " ".join(clean_search.split())[:120]
            output = search_catalog_tool(query=clean_search, limit=4)
            return {"tool": "search_catalog", "result": output}

        # 4. Rating, Price Range, and Review Sentiment Intent (e.g. "fetch x product with ratings of 4 or more")
        rating_match = re.search(r"(?:rating|ratings|rated|stars?)\s*(?:of|>=|above|greater than|at least|\:)?\s*([0-5](?:\.[0-9]+)?)\s*(?:stars?|or more|\+|and above)?", text_lower)
        star_plus_match = re.search(r"([0-5](?:\.[0-9]+)?)\s*(?:\+|stars?\s*(?:or more|\+)?)\s*(?:rating|rated)?", text_lower)
        
        has_rating_query = bool(rating_match or star_plus_match or "rating" in text_lower or "rated" in text_lower)
        has_price_query = bool(re.search(r"\$?[0-9]+", text_lower) and any(w in text_lower for w in ["under", "below", "less than", "between", "from", "price", "budget", "$"]))
        has_fetch_query = bool(text_lower.startswith("fetch") or text_lower.startswith("find") or text_lower.startswith("show me") or text_lower.startswith("get"))

        if has_rating_query or (has_price_query and has_fetch_query) or "review sentiment" in text_lower or "reviews and rating" in text_lower:
            # Extract min/max rating
            min_rating = None
            max_rating = None
            if rating_match:
                try: min_rating = float(rating_match.group(1))
                except Exception: pass
            elif star_plus_match:
                try: min_rating = float(star_plus_match.group(1))
                except Exception: pass

            # Extract price range
            min_price = None
            max_price = None
            between_match = re.search(r"(?:between|from)\s*\$?([0-9]+(?:\.[0-9]+)?)\s*(?:and|to|-)\s*\$?([0-9]+(?:\.[0-9]+)?)", text_lower)
            if between_match:
                min_price = float(between_match.group(1))
                max_price = float(between_match.group(2))
            else:
                under_match = re.search(r"(?:under|below|less than|max(?:imum)?)\s*\$?([0-9]+(?:\.[0-9]+)?)", text_lower)
                if under_match:
                    max_price = float(under_match.group(1))
                above_match = re.search(r"(?:above|over|more than|min(?:imum)?)\s*\$?([0-9]+(?:\.[0-9]+)?)", text_lower)
                if above_match:
                    min_price = float(above_match.group(1))

            # Extract category hints
            category = None
            if any(w in text_lower for w in ["cleaning", "cleaner", "degreaser", "mortar haze", "sweeping", "vac"]):
                category = "Commercial Cleaning & Jobsite Prep"
            elif any(w in text_lower for w in ["flooring", "tile", "mortar", "underlayment", "cutter", "self level", "trowel", "adhesive"]):
                category = "Flooring Installation & Surface Prep"
            elif any(w in text_lower for w in ["power tool", "drill", "saw", "rotary hammer"]):
                category = "Power Tools & Equipment"
            elif any(w in text_lower for w in ["safety", "ppe", "respirator", "hard hat", "goggles"]):
                category = "Safety & Jobsite PPE"

            # Extract clean search query from fetch command
            clean_query = text_lower
            for remove_phrase in [
                "fetch", "find me", "find", "show me", "get me", "get", "with ratings of", "with rating of", 
                "with ratings", "or more", "and above", "stars or more", "stars", "star", "ratings", "rating",
                "materials", "supplies", "products", "product", "items", "item", "options", "stuff", "tools"
            ]:
                clean_query = re.sub(rf"\b{re.escape(remove_phrase)}\b", " ", clean_query)

            # Strip price phrases cleanly
            clean_query = re.sub(r"\b(?:between|from)\s*\$?[0-9]+(?:\.[0-9]+)?\s*(?:and|to|-)\s*\$?[0-9]+(?:\.[0-9]+)?\b", " ", clean_query)
            clean_query = re.sub(r"\b(?:under|below|less than|above|over|more than|max|min)\s*\$?[0-9]+(?:\.[0-9]+)?\b", " ", clean_query)
            clean_query = re.sub(r"\$[0-9]+(?:\.[0-9]+)?", " ", clean_query)
            clean_query = re.sub(r"\b[0-9]+(?:\.[0-9]+)?\b", " ", clean_query)

            for remove_word in ["between", "and", "to", "from", "under", "below", "above", "over", "more", "less", "than", "budget", "price"]:
                clean_query = re.sub(rf"\b{remove_word}\b", " ", clean_query)

            clean_query = " ".join(clean_query.split())

            # If clean_query is just the category or empty, don't restrict SQL LIKE search
            if clean_query in ["flooring", "cleaning", "safety", "fastener", "fasteners", "material", "materials", "tool", "tools"]:
                clean_query = ""

            # Detect sentiment keywords
            sentiment = None
            for s_keyword in ["dust", "efflorescence", "odor", "smell", "durability", "rebar", "battery", "noise", "easy", "speed", "cure", "cracking"]:
                if s_keyword in text_lower:
                    sentiment = s_keyword
                    break

            output = filter_products_by_reviews_and_price_tool(
                query=clean_query if len(clean_query) > 2 else None,
                min_price=min_price,
                max_price=max_price,
                min_rating=min_rating,
                max_rating=max_rating,
                sentiment=sentiment,
                category=category,
                limit=4
            )

            return {"tool": "filter_products_by_reviews_and_price", "result": output}

        # 3. Comparison Intent
        if "compare" in text_lower or (" vs " in text_lower and not text_lower.startswith("what")):
            # Look for 2 products mentioned
            all_prods = query_products(limit=50)
            found_prods = []
            for p in all_prods:
                p_brand = p["brand"].lower()
                p_name_words = [w.lower() for w in p["name"].split()[:3]]
                if p["id"].lower() in text_lower or any(word in text_lower for word in p_name_words):
                    found_prods.append(p["id"])
                    if len(found_prods) >= 2:
                        break
            if len(found_prods) >= 2:
                output = compare_products_tool(found_prods[0], found_prods[1])
                return {"tool": "compare_products", "result": output}

        # 3. Product Reviews / Sentiment Intent
        review_triggers = ["review", "reviews", "people say", "contractors say", "what do buyers say", "battery life", "durability", "rebar", "is it good for", "does it hold up"]
        if any(rt in text_lower for rt in review_triggers):
            # Check if a specific product is referenced
            all_prods = query_products(limit=50)
            for p in all_prods:
                if p["id"].lower() in text_lower or p["brand"].lower() in text_lower or any(w.lower() in text_lower for w in p["name"].split()[:2]):
                    output = ask_product_reviews_tool(p["id"], user_text)
                    return {"tool": "ask_product_reviews", "product_id": p["id"], "result": output}

        # 4. Specific Product Specs Intent
        specs_triggers = ["specs", "specifications", "voltage", "amperage", "details on", "tell me about", "what is the weight", "warranty"]
        if any(st in text_lower for st in specs_triggers):
            all_prods = query_products(limit=50)
            for p in all_prods:
                if p["id"].lower() in text_lower or any(w.lower() in text_lower for w in p["name"].split()[:2]):
                    output = get_product_details_tool(p["id"])
                    return {"tool": "get_product_details", "product_id": p["id"], "result": output}

        return None

    def stream_chat(
        self,
        messages: List[Dict[str, str]],
        selected_product_id: Optional[str] = None,
        session_id: Optional[str] = None
    ) -> Generator[Dict[str, Any], None, None]:
        """
        Runs the e-commerce assistant conversation loop with persistent conversational memory.
        Yields chunks for Streamlit live rendering:
        - {"type": "tool_call", "tool": name, "input": str}
        - {"type": "tool_result", "result": str}
        - {"type": "content", "delta": str}
        """
        user_message = messages[-1]["content"] if messages else ""

        # Step 1: Context injection if a product card is currently active / being viewed
        active_product_context = ""
        if selected_product_id:
            p = get_product_by_id(selected_product_id)
            if p:
                active_product_context = (
                    f"\n[CURRENTLY VIEWED PRODUCT]: {p['name']} (ID: {p['id']}, Price: ${p['price']:.2f}, "
                    f"Rating: {p['rating']}★, Category: {p['category']}, In Stock: {p['stock']} units)"
                )

        # Inject memory of user's past recorded sessions
        past_memory_context = ""
        try:
            past_summary = get_past_sessions_summary(exclude_session_id=session_id)
            if past_summary:
                past_memory_context = f"\n\n[USER PAST RECORDED CHAT SESSIONS & CONTEXT]:\n{past_summary}\nUse this past conversation context if the user references previous discussions or items."
        except Exception:
            pass

        # Step 2: Check direct tool heuristics
        heuristic = self.detect_direct_intent_and_execute(user_message)
        tool_results_context = ""

        if heuristic:
            yield {"type": "tool_call", "tool": heuristic["tool"], "input": user_message}
            yield {"type": "tool_result", "result": heuristic["result"]}
            tool_results_context = f"\n[TOOL RESULT FOR {heuristic['tool'].upper()}]:\n{heuristic['result']}\n"
        else:
            # Automatic catalog search for shopping questions
            search_intent_words = ["find", "search", "looking for", "recommend", "best", "cheap", "cordless", "hammer", "saw", "drill", "fastener", "screw", "level", "concrete", "mask", "adhesive"]
            if any(w in user_message.lower() for w in search_intent_words):
                search_res = search_catalog_tool(query=user_message, limit=3)
                yield {"type": "tool_call", "tool": "search_catalog", "input": user_message}
                yield {"type": "tool_result", "result": search_res}
                tool_results_context = f"\n[CATALOG SEARCH RESULTS]:\n{search_res}\n"

        # Step 3: LLM Synthesis with Ollama
        system_content = SYSTEM_PROMPT + active_product_context + past_memory_context
        if tool_results_context:
            system_content += f"\nRelevant store data gathered for this inquiry:\n{tool_results_context}\nSynthesize a clear, helpful response using this data."

        formatted_messages = [SystemMessage(content=system_content)]
        for m in messages[:-1]:
            if m["role"] == "user":
                formatted_messages.append(HumanMessage(content=m["content"]))
            elif m["role"] == "assistant":
                formatted_messages.append(AIMessage(content=m["content"]))

        formatted_messages.append(HumanMessage(content=user_message))

        # Check if Ollama LLM is reachable
        conn = self.check_connection()
        if not conn["connected"]:
            # Offline mock synthesis fallback so the user can test the app immediately
            if heuristic:
                yield {
                    "type": "content",
                    "delta": f"(Ollama is offline or loading; showing direct store tool output):\n\n{heuristic['result']}"
                }
            elif tool_results_context:
                yield {
                    "type": "content",
                    "delta": f"(Ollama is offline or loading; showing matching catalog results):\n\n{tool_results_context}"
                }
            else:
                yield {
                    "type": "content",
                    "delta": (
                        f"⚠️ **Ollama is not currently reachable** at `{self.ollama_base_url}`.\n\n"
                        f"Please verify that Ollama is running (`ollama serve` or start the Ollama desktop app), "
                        f"and ensure you have pulled a model like `ollama run {self.model_name}`.\n\n"
                        f"You can also change the model or host URL in the sidebar settings."
                    )
                }
            return

        # Stream from Ollama
        try:
            for chunk in self._llm.stream(formatted_messages):
                yield {"type": "content", "delta": chunk.content}
        except Exception as e:
            # In case model streaming fails or model not found
            yield {
                "type": "content",
                "delta": (
                    f"⚠️ Error communicating with model `{self.model_name}`: {str(e)}\n\n"
                    f"If the model is not pulled yet, run in your terminal: `ollama pull {self.model_name}`."
                )
            }
