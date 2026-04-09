<<<<<<< HEAD
# Aletheia
Agentic Research Intelligence System

Aletheia is a multi-agent research platform for retrieving, reasoning over, and synthesizing academic knowledge. It combines vector search, PDF ingestion, hierarchical reasoning, and a Streamlit dashboard for a complete research assistant experience.

## Tech Stack
- Orchestration: LangGraph, LangChain, FastAPI
- LLM / AI: Groq (via `langchain-groq`), HuggingFace `sentence-transformers`
- Vector storage: ChromaDB (local) + Supabase `pgvector`
- Backend: FastAPI
- Frontend: Streamlit
- Optional: MCP server integration for Cursor / Claude Desktop

## What is included
- `api/` — FastAPI backend and research endpoints
- `ui/` — Streamlit dashboard interface
- `agents/` — multi-agent workflow nodes for collection, analysis, critique, and synthesis
- `rag/` — PDF ingestion and vector store helpers
- `db/` — Supabase client and persistence logic
- `mcp_server/` — optional agent server integration for MCP-enabled clients
- `tools/` — optional external resource search helpers

## Prerequisites
- Python 3.12+
- Git
- Supabase project with tables and storage bucket
- Optional internet access for DuckDuckGo resource links

## Setup
1. Clone the repo if you have not already:
```bash
git clone https://github.com/Karna2006/Aletheia.git
cd Aletheia
```

2. Create and activate a Python virtual environment:
```bash
python -m venv venv
# Windows
venv\Scripts\Activate.ps1
# macOS / Linux
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file from the example:
```bash
copy .env.example .env
```

5. Set the required environment variables in `.env`.

## Required environment variables
Use `.env.example` as a template.

- `SUPABASE_URL` — your Supabase project URL
- `SUPABASE_SERVICE_KEY` — Supabase service role key (preferred)
- `SUPABASE_ANON_KEY` — Supabase anon key (fallback)
- `GROQ_API_KEY` — API key for Groq LLM access
- `GROQ_MODEL` — model name (default: `llama-3.3-70b-versatile`)
- `API_BASE_URL` — backend URL used by the Streamlit UI (default: `http://localhost:8000`)
- `ENV` — `development` or `production`
- `CHROMA_PERSIST_DIR` — local ChromaDB persistence directory (default: `./chroma_db`)
- `PDF_CHUNK_SIZE` — size of PDF embedding chunks (default: `500`)
- `PDF_CHUNK_OVERLAP` — overlap between PDF chunks (default: `50`)

## Supabase requirements
Aletheia stores runs, papers, and PDF content in Supabase. Your project should include:
- Tables: `runs`, `papers`, `pdf_documents`, `pdf_chunks`
- Storage bucket: `research-pdfs`
- Optional RPC: `match_pdf_chunks` for vector search over PDF embeddings

## Running the application
Start the backend:
```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

Start the frontend:
```bash
streamlit run ui/app.py
```

Then open the Streamlit app in your browser.

## Optional MCP integration
See `mcp_server/README.md` for instructions to connect Aletheia as an MCP server to Cursor or Claude Desktop.

## Notes
- The backend will still run if optional DuckDuckGo support is unavailable.
- The Streamlit UI uses a local mock token in development.
- Keep your `.env` file private; it is ignored by Git.
=======
# Multi-Agent AI Research System

## Description
This project is a complete, production-quality Multi-Agent AI Research System powered by **LangGraph** for multi-agent orchestration and entirely free-tier solutions such as the **Groq API** (`llama-3.3-70b-versatile`). It features a powerful Retrieval-Augmented Generation (RAG) pipeline utilizing local semantic retrieval with **ChromaDB** and HuggingFace's `sentence-transformers`. The system exposes its research capabilities via the Model Context Protocol (**FastMCP**), allowing seamless integration with Claude Desktop and Cursor. Finally, the user experience is wrapped in an interactive, clean **Streamlit** UI, designed for robust functionality and free deployment.

## Architecture

```text
               +-------------------------------------------------+
               |                   User / UI                     |
               +-------------------------------------------------+
                         |                          |
                 [ MCP / Streamlit ]                |
                         |                          |
    +------------------------------------------------------------+
    |                    LangGraph Orchestrator                  |
    +------------------------------------------------------------+
             |                     |                    |
      +---------------+    +---------------+     +---------------+
      |  Collector    |--->|   RAG Agent   |     |               |
      |    Agent      |    |  (ChromaDB)   |     |    db/        |
      | (Async APIs)  |    +---------------+     | (SQLite Log)  |
      +---------------+            |             |               |
             |                     v             +---------------+
      +---------------+    +---------------+            ^
      |   Analyst     |<---|    Critic     |            |
      |    Agent      |    |    Agent      |            |
      | (Groq Extrac.)|--->|  (Scoring)    |            |
      +---------------+    +---------------+            |
                                   |                    |
                           +---------------+            |
                           |  Synthesizer  |------------+
                           |    Agent      |
                           +---------------+
```

## Features
- **Concurrent API Collection**: Uses `asyncio` and `httpx` to gather papers from arXiv, OpenAlex, and Semantic Scholar in parallel without requiring authentication.
- **Local RAG Integration**: Embeds abstracts locally using HuggingFace's `all-MiniLM-L6-v2` and persists them using ChromaDB.
- **Structured Extraction**: Enforces strict JSON output via Groq LLM to extract methodologies, findings, and limitations from unformatted academic texts.
- **Automated Criticism & Retry Loop**: A CriticAgent evaluates papers and cycles poorly extracted documents back through the AnalystAgent up to 2 times.
- **Stateful Orchestration**: LangGraph heavily typifies the shared state, capturing inputs, papers, evaluation metrics, and final synthesis.
- **Model Context Protocol**: Fully compatible MCP Server via `FastMCP` allowing immediate usage of tools like `search_and_analyze` in Claude Desktop.

## Tech Stack

| Component | Technology | Description |
| --------- | ---------- | ----------- |
| Orchestration | LangGraph | Stateful workflow management for agents |
| Intelligence | Groq API | Free-tier LLM processing (llama-3.3-70b) |
| Prompt & Tools| LangChain | Agent primitives and prompt templates |
| Local RAG | ChromaDB + HF | Persistent vector DB using sentence-transformers |
| MCP Server | FastMCP | Exposes pipeline tools to IDEs & Claude Desktop |
| Frontend | Streamlit | Python-based rich interactive web interface |
| Storage | SQLite | Built-in database for persistent history logging |
| Comm | httpx / asyncio| Concurrent academic source API requests |

## Quickstart

1. **Clone the repository:**
   ```bash
   git clone <repository_url>
   cd <repository_folder>
   ```

2. **Create a virtual environment and install dependencies:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Set up Environment Variables:**
   ```bash
   cp .env.example .env
   # Open .env and add your GROQ_API_KEY
   ```

4. **Run the Streamlit application:**
   ```bash
   streamlit run ui/app.py
   ```

## MCP Setup Instructions

To connect this research system to an MCP-compatible client like Claude Desktop:

1. Build/run the MCP server locally using FastMCP.
2. Open your `claude_desktop_config.json`:
   - On Mac: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - On Windows: `%APPDATA%\Claude\claude_desktop_config.json`
3. Add the following entry to the `mcpServers` configuration:
   ```json
   {
     "mcpServers": {
       "research_agent": {
         "command": "python",
         "args": ["-m", "fastmcp", "run", "mcp_server/server.py", "--name", "ResearchAgent"]
       }
     }
   }
   ```
4. Restart Claude Desktop. The `search_and_analyze`, `semantic_search_papers`, `get_paper_details`, and `list_run_history` tools are now available!

## Agent Details

### CollectorAgent
Query academic sources (Semantic Scholar, OpenAlex, arXiv) asynchronously in parallel utilizing `httpx` and `asyncio.gather()`. It retrieves raw paper metadata including title, abstracts, links, citation counts, and dynamically adapts responses into a standardized dictionary format.

### RAGAgent
Given the list of collected and deduplicated papers, it handles chunking their abstracts into 200-token chunks with 20-token overlaps, embedding them fully locally using the HuggingFace `all-MiniLM-L6-v2` model, and securely persisting them within ChromaDB for future semantic retrieval mechanisms without using an external API.

### AnalystAgent
Interacts closely with the Groq API taking batched papers to extract dense metadata components such as the research question, core methodology, key findings list, relevant limitations, and auto-generated tags using strict JSON prompts.

### CriticAgent
Acts as a quality evaluator evaluating the papers returned by the AnalystAgent. It scores papers on relevance (via keyword associations) and quality attributes (recency, citation amounts), returning structured feedback while signaling if the AnalystAgent needs to process failing papers again via LangGraph's conditional edge.

### SynthesizerAgent
Assembles an actionable review output leveraging both the highest-scoring papers and specific RAG-retrieved chunks. It generates a final JSON document filled with an executive summary, consensus points, areas for future exploration, and a rationale for why the topmost papers stand out.

## Example Output

![Example Output Placeholder](##placeholder_for_streamlit_ui_screenshot##)

## Free Deployment Guide

- **Streamlit UI**: You can host the Streamlit UI entirely for free on HuggingFace Spaces.
  - Create a Space and choose the `Streamlit` hardware configuration.
  - Upload your codebase, explicitly copy across `requirements.txt`.
  - Provide your `GROQ_API_KEY` under the space "Secrets" tab.
- **MCP Server**: FastMCP operates as a local subprocess for Claude Desktop; thus, MCP bridging must be run locally on your desktop infrastructure.

## License

MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
>>>>>>> 0fb448ea (Research Agent)
