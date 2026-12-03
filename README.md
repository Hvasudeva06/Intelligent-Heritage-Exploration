# Intelligent Heritage Exploration

AI-powered **Intelligent Heritage Exploration** chatbot, featuring **SHREE** — an interactive heritage guide powered by a **3 + 1 node LangGraph** RAG pipeline.

## Tech Stack

- **API Framework:** FastAPI, Uvicorn, Pydantic
- **Database:** SQLAlchemy (PostgreSQL / SQLite fallback)
- **AI & Orchestration:** LangGraph, LangChain, OpenAI-compatible LLM providers (Groq, Gemini, DeepSeek, OpenRouter)
- **Voice (Optional):** Sarvam AI STT / TTS

## LangGraph Chat Architecture (3 + 1 Nodes)

The RAG pipeline in `app/services/rag.py` (`run_rag_chat`) runs a compiled singleton `StateGraph` (`get_rag_graph()`):

```mermaid
flowchart TD
    A["START"] --> B["1. load_context"]
    B --> C{"Conditional Route"}
    C -- "Substantive query" --> D["2. retrieve_knowledge"]
    C -- "Greeting / ack" --> E["3. generate_response"]
    D --> E
    E --> F["4. final_guardrail (+1)"]
    F --> G["END"]
```

1. **`load_context`**: Loads site/node prompts, spot summaries, and site facts from the database, and classifies whether vector retrieval is needed.
2. **`retrieve_knowledge`** *(conditional)*: Searches the site's `InMemoryVectorStore` for top relevant chunks. Skipped for simple greetings to reduce latency.
3. **`generate_response`**: Builds the grounded system prompt + conversation history and invokes the configured LLM.
4. **`final_guardrail` (+1)**: Strips markdown formatting for clean plain-speech/TTS output and provides a safe fallback if the response is empty or leaks prompt markers.

## Setup & Run Locally

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment variables**
   Copy `.env.example` to `.env` and fill in your `DATABASE_URL` and an LLM API key (`GROQ_API_KEY`, `GEMINI_API_KEY`, `DEEPSEEK_API_KEY`, or `OPENROUTER_API_KEY`):
   ```bash
   cp .env.example .env
   ```

3. **Start the FastAPI server**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
   API docs will be available at `http://localhost:8000/docs`.

4. **Run the Streamlit Chatbot UI (optional)**
   ```bash
   streamlit run intelligent-heritage-chatbot/streamlit_app.py
   ```
   Set `BACKEND_URL=http://127.0.0.1:8000` to connect Streamlit to the local backend instead of the deployed Render URL.

## Running Tests

```bash
python3 -m pytest tests/test_rag.py -v
```
