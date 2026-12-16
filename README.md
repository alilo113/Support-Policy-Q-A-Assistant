# Support Policy Q&A Assistant

A fintech support assistant that answers questions from a collection of policy and support PDFs. It combines Pinecone vector search with Gemini generation and exposes the result through a FastAPI backend and a React chat interface.

Answers are grounded in retrieved document chunks, include source citations, and return `Insufficient evidence in indexed sources to answer this question.` when the indexed sources do not contain enough information.

## Features

- Retrieval-augmented answers for fintech support questions
- Inline `[Source N]` citations
- Source document names and PDF page numbers
- Streaming Server-Sent Events response
- React chat UI with suggested questions and loading/error states
- Safe fallback for unanswered or weakly supported questions

## Project Structure

```text
.
├── server.py               # FastAPI HTTP endpoints
├── retrieval.py            # Pinecone retrieval and Gemini generation
├── chunker.py              # PDF text extraction and chunking
├── vector_storage.py       # Pinecone index creation and document upsert
├── data/                   # Source PDF files (created locally)
├── tests/
│   └── test_rag_sources.py # RAG and API endpoint tests
└── frontend/
    ├── src/                # React and TypeScript UI
    └── package.json        # Frontend dependencies and scripts
```

## Prerequisites

- Python 3.10 or newer
- Node.js 18 or newer
- A Pinecone API key
- A Google Gemini API key
- PDF policy/support documents placed in `data/`

## Setup

### 1. Create the Python environment

From the project root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install fastapi uvicorn python-dotenv google-genai pinecone langchain-core langchain-text-splitters pdfplumber pydantic
```

If PowerShell blocks virtual environment activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### 2. Configure environment variables

Create a `.env` file in the project root:

```dotenv
PINECONE_API_KEY=your_pinecone_api_key
GEMINI_API_KEY=your_gemini_api_key
```

The `.env` file is ignored by Git.

### 3. Add source PDFs

Place policy and support PDFs in the `data/` directory. The filename and PDF page number are preserved as source metadata.

```text
data/
├── How do I check my transfer status.pdf
├── When will my money arrive.pdf
└── other-support-policy.pdf
```

### 4. Build the vector store

Run the indexing script once, and whenever the source PDFs change:

```powershell
python vector_storage.py
```

This creates the Pinecone index `fintech-support-index` if needed and uploads chunks to the `fintech-support` namespace. The index uses the hosted `llama-text-embed-v2` embedding model in AWS `us-east-1`.

### 5. Install frontend dependencies

```powershell
cd frontend
npm install
cd ..
```

## Running the Application

Start the FastAPI backend from the project root:

```powershell
uvicorn server:app --reload
```

The API is available at `http://127.0.0.1:8000`.

In a second terminal, start the React frontend:

```powershell
cd frontend
npm run dev
```

Open the local URL printed by Vite, typically `http://localhost:5173`. Vite proxies `/question` requests to `http://127.0.0.1:8000` by default.

To use another backend address, set `VITE_API_PROXY_TARGET` before starting Vite:

```powershell
$env:VITE_API_PROXY_TARGET="http://127.0.0.1:8000"
npm run dev
```

## API

### Standard answer

```http
POST /question
Content-Type: application/json

{"prompt": "How do I check my transfer status?"}
```

Example response:

```json
{
  "response": "Open your account activity list [Source 1].",
  "sources": [
    {
      "id": 1,
      "source": "How do I check my transfer status.pdf",
      "page": 3,
      "snippet": "Use the tracker in your account."
    }
  ]
}
```

### Streaming answer

```http
POST /question/stream
Content-Type: application/json

{"prompt": "How do I check my transfer status?"}
```

The endpoint streams `text/event-stream` frames. Token frames contain generated text, and the final `done` frame contains the matching source metadata:

```text
data: {"type":"token","text":"Open your account activity list "}

data: {"type":"token","text":"[Source 1]."}

data: {"type":"done","sources":[{"id":1,"source":"How do I check my transfer status.pdf","page":3,"snippet":"Use the tracker in your account."}]}
```

## Tests

Run the backend test suite from the project root:

```powershell
python -m unittest tests/test_rag_sources.py
```

The tests cover citation formatting, insufficient evidence, grounded model responses, streaming events, and API handlers.

Build the frontend production bundle:

```powershell
cd frontend
npm run build
```

## Generation Behavior

The system prompts Gemini to answer only from the retrieved source blocks, cite factual claims with `[Source X]`, and avoid assumptions or unsupported regulatory advice. Retrieval temperature is set to `0.0`, and the assistant defaults to the insufficient-evidence response when no relevant context is found or when Gemini determines that the sources are not enough.
