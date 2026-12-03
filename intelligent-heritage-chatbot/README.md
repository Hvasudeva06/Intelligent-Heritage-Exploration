# Intelligent Heritage Exploration Using Agentic AI — SHREE Streamlit App

A responsive, heritage-themed Streamlit frontend for demonstrating the **SHREE** AI guide from the existing **Dharohar Setu / Humsafar** FastAPI backend.

This frontend contains **no** local AI/LLM logic, **no** database, and **no** LLM provider keys. All heritage site data, node metadata, RAG retrieval, and AI responses come directly from the existing FastAPI backend over HTTP.

## Key Features

- **Left Sidebar (Heritage Exploration)**:
  - Unobtrusive `Connected` status pill (technical details tucked into a collapsed **System Status** expander).
  - **Heritage Site** selector fetched live from `GET /sites?all_sites=true`.
  - **Heritage Nodes** list with total node count and the active node highlighted in `#C69A2D`.
  - **New Conversation** button that clears only the active node's chat history while preserving the selected site and node.
- **Node Context & Verified Images**:
  - Compact node card showing site breadcrumb, stop number, entrance badge, and node description.
  - Node-specific images are displayed only when unique to that node and reachable; shared site-level images (such as Qutub Minar's site photo attached to all nodes) are clearly labeled inside **Site & Historical Details** rather than misrepresenting individual nodes.
- **SHREE Conversational Experience**:
  - Native `st.chat_message` and `st.chat_input` components for unclipped, naturally wrapping responses and multi-turn follow-up questions.
  - Node-aware welcome message and clickable **Suggested Topics** chips (e.g., *History*, *Architecture*, *Cultural Significance*, *Inscriptions*, *Why is it famous?*, *Interesting Facts*) that submit real queries to `POST /chat/`.

## Project Structure

```text
intelligent-heritage-chatbot/
├── .streamlit/
│   └── config.toml              # Light heritage theme & minimal toolbar config
├── streamlit_app.py             # Main Streamlit application & chat UI
├── requirements.txt             # Frontend-only Python dependencies
├── .env.example                 # Environment variable template (BACKEND_URL)
├── README.md                    # Setup, architecture, and API documentation
├── services/
│   ├── __init__.py
│   └── backend_client.py        # Typed HTTP client for FastAPI backend
└── components/
    ├── __init__.py
    ├── theme.py                 # Heritage palette CSS & responsive layout rules
    └── heritage_cards.py        # Compact node context panel & image resolution
```

## Setup & Run

1. Navigate to the project directory:
   ```bash
   cd intelligent-heritage-chatbot
   ```

2. (Optional) Configure the backend URL via `.env` (defaults to `https://humsafar-backend-5u74.onrender.com`):
   ```bash
   cp .env.example .env
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the Streamlit app on port `8505`:
   ```bash
   streamlit run streamlit_app.py --server.port 8505
   ```

## Backend Endpoints Used

| Purpose | Method & Path | Notes |
| --- | --- | --- |
| Service info | `GET /` | Returns `service`, `version`, `assistant` (`SHREE`), and `status`. |
| Health check | `GET /health` | Returns `{"status": "ok"}`. |
| List heritage sites | `GET /sites?all_sites=true` | Returns all heritage sites across locations (e.g., Sonipat, Delhi). |
| Site & node details | `GET /sites/{site_id}` | Returns `SiteDetailResponse` including `nodes` (`id`, `name`, `sequence_order`, `is_king`, `description`, `images`, `qr_code_value`). |
| Heritage chatbot | `POST /chat/` | Sends `ChatRequest` (`site_id`, `node_id`, `qr_value`, `message`, `history`) and receives `{"reply": "..."}`. |

## Conversation Context & Memory

- The FastAPI backend `POST /chat/` endpoint is stateless for anonymous sessions (no server-side `conversation_id` or `thread_id` parameter) and accepts the full `history` array (`[{"role": "user" | "assistant", "content": "..."}]`) on each turn.
- This frontend maintains isolated conversation histories in `st.session_state.chat_histories` keyed by `"{site_id}:{node_id}"`, so switching nodes never mixes context and **New Conversation** resets only the active node's thread.
