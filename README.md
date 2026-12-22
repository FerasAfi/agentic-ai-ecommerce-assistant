# 🔨 ProBuild Supply
### E-Commerce Assistant for Construction Supplies

<p>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11 or newer">
  <img src="https://img.shields.io/badge/Streamlit-Storefront-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit storefront">
  <img src="https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker ready">
  <img src="https://img.shields.io/badge/SQLite-Data%20Storage-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite data storage">
  <img src="https://img.shields.io/badge/Ollama-Optional-111111?style=for-the-badge&logo=ollama&logoColor=white" alt="Ollama optional">
</p>

A practical storefront demo for contractors, builders, and DIYers. Explore construction products, compare specifications, ask questions about real-world reviews, and manage a jobsite cart—all from one Streamlit app.

**Works without an LLM:** catalog search and direct assistant tools run locally. Connect Ollama when you want model-generated chat responses and image summaries.

> **Demo project:** checkout, inventory, and order tracking use local sample data. No payments are processed, and there are no live inventory, shipping, or fulfillment integrations.

## 🖼️ App screenshot

<!-- Add the screenshot file at docs/images/storefront.png. -->
<p align="center">
  <img src="docs/images/storefront.png" alt="ProBuild Supply storefront screenshot" width="100%">
</p>

## ✨ What you can do

| Capability | What it does |
| --- | --- |
| 🧰 **Explore the catalog** | Browse construction products and filter by category, price, rating, keywords, and stock. |
| 🔎 **Ask product questions** | Search specifications, contractor reviews, and manufacturer Q&A with assistant tools. |
| ⚖️ **Compare products** | Review product details and trade-offs side by side. |
| 🛒 **Manage a jobsite cart** | Add or remove products, review the subtotal and estimated tax, and check out a demo order. |
| 🚚 **Track sample orders** | Look up seeded orders and view their status, estimated delivery, and timeline. |
| 📸 **Search with a photo** | Upload a product image for catalog matching; local image analysis provides a fallback when Ollama Vision is unavailable. |
| 💬 **Keep chat history** | Save consultation sessions in SQLite and revisit recent conversations. |

## 🏗️ Architecture diagram

```mermaid
flowchart LR
    Browser[Streamlit storefront] --> Assistant[E-commerce assistant]
    Assistant --> Tools[Catalog and shopping tools]
    Tools --> SQLite[(SQLite)]
    Tools --> Chroma[(ChromaDB)]
    Browser --> Vision[Photo recognition]
    Vision --> SQLite
    Assistant -. optional .-> Ollama[Ollama text and vision models]
    Vision -. optional .-> Ollama

    classDef ui fill:#1d4ed8,color:#fff,stroke:#93c5fd
    classDef ai fill:#6d28d9,color:#fff,stroke:#c4b5fd
    classDef data fill:#047857,color:#fff,stroke:#6ee7b7
    class Browser ui
    class Assistant,Tools,Vision ai
    class SQLite,Chroma data
```

| Layer | Responsibility |
| --- | --- |
| **Streamlit UI** | Storefront, visual search, chat, cart, and order lookup |
| **Assistant and tools** | Product discovery, review lookup, comparisons, cart actions, and order tracking |
| **SQLite** | Product catalog, cart, sample orders, and saved chat sessions |
| **ChromaDB** | Persistent semantic search over product details, reviews, and Q&A |
| **Ollama (optional)** | Local text generation and image summaries; direct tools and local fallbacks remain available without it |

## 🚀 Start with Docker

Install Docker Engine and the Docker Compose plugin, then run:

```sh
docker compose up --build
```

Open [http://localhost:8501](http://localhost:8501). The app initializes the sample catalog on first startup. No Ollama model download is needed for local catalog and direct-tool workflows.

### Enable local AI with Ollama

Start the app and Ollama service using the `llm` profile:

```sh
docker compose --profile llm up --build -d
docker compose exec ollama ollama pull llama3.2
docker compose exec ollama ollama pull gemma3:4b
```

`llama3.2` is the default text model; `gemma3:4b` is the default vision model. Model downloads can take time and disk space. Once available, the app uses Ollama for generated responses and photo summaries.

To change model names or connect to a different Ollama endpoint, copy `.env.example` to `.env` and edit the values. Docker Compose reads `.env` automatically. `OLLAMA_BASE_URL` must be reachable **from inside the app container**.

### Persistent data

Compose stores application data in the `app-data` volume and downloaded Ollama models in `ollama-models`. Stopping the services with `docker compose down` preserves both.

> **Careful:** `docker compose down -v` removes the volumes, including saved chats, cart/order data, the vector index, and downloaded models.

## 💻 Run locally

Python 3.11 or newer is recommended. From the project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

For macOS/Linux, activate the environment with `source .venv/bin/activate` instead. Then open [http://localhost:8501](http://localhost:8501).

Ollama is optional. To enable generated chat and vision responses, install Ollama separately and pull `llama3.2` and `gemma3:4b`. The local default endpoint is `http://localhost:11434`; override it and the model defaults with environment variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_MODEL` | `llama3.2` | Chat model |
| `VISION_MODEL` | `gemma3:4b` | Image-summary model |
| `APP_DATA_DIR` | `db/` | Directory for SQLite and ChromaDB data |

On Windows, `.\run.ps1` launches Streamlit using the project `.venv`.

## 🧪 Run the checks

```powershell
python tests/test_store.py
```

The script checks database setup and queries, cart operations, vector retrieval, assistant tools, photo search, chat sessions, and order tracking.

> **Test data warning:** tests force-reload the local product database and modify cart/order data. Do not run them against data you need to keep.

## 🗂️ Project layout

```text
agent/
  ecommerce_assistant.py  Assistant orchestration and chat behavior
  photo_recognition.py    Image analysis and visual catalog search
  tools.py                Product, review, cart, and order tools
data/
  construction_products.json  Catalog seed data
db/
  database.py             SQLite schema and persistence
  vector_store.py         ChromaDB and local search fallback
scripts/                  Catalog maintenance scripts
tests/                    Local store and assistant checks
app.py                    Streamlit storefront
compose.yaml              App and optional Ollama services
Dockerfile                Container image definition
requirements.txt          Python dependencies
```
