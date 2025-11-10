import os
import pathlib
import uuid
from dotenv import load_dotenv, find_dotenv
from openai import OpenAI
import chromadb
from chromadb.config import Settings
import PyPDF2

# ==========================================================
# 🔹 Disable Chroma telemetry (silence warnings)
# ==========================================================
os.environ["ANONYMIZED_TELEMETRY"] = "False"
os.environ["CHROMA_TELEMETRY_ENABLED"] = "False"
os.environ["CHROMA_USE_OPENAI_EMBEDDINGS"] = "False"
os.environ["CHROMA_DISABLE_TELEMETRY"] = "True"

# ==========================================================
# 🔹 Load environment variables
# ==========================================================
load_dotenv(find_dotenv())
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY not set in environment or .env file")

# ==========================================================
# 🔹 Define key paths
# ==========================================================
ROOT = pathlib.Path(__file__).resolve().parents[1]
DB_DIR = ROOT / "db"
DATA_DIR = ROOT / "data"

# ==========================================================
# 🔹 OpenAI wrappers (Direct SDK use)
# ==========================================================
class SimpleOpenAIEmbeddings:
    """Generate embeddings using the official OpenAI SDK."""

    def __init__(self, model="text-embedding-3-small"):
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model = model

    def embed_documents(self, texts):
        """Embed multiple documents."""
        res = self.client.embeddings.create(model=self.model, input=texts)
        return [d.embedding for d in res.data]

    def embed_query(self, text):
        """Embed a single query."""
        res = self.client.embeddings.create(model=self.model, input=[text])
        return res.data[0].embedding


class SimpleChatOpenAI:
    """Chat completion wrapper using OpenAI API directly."""

    def __init__(self, model="gpt-4o-mini", temperature=0.2):
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model = model
        self.temperature = temperature

    def ask(self, prompt: str) -> str:
        """Send a chat completion request."""
        res = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=self.temperature,
        )
        return res.choices[0].message.content

# ==========================================================
# 🔹 Helper: extract text from files
# ==========================================================
def extract_text_from_file(filepath):
    """Extract text from .txt or .pdf file."""
    text = ""
    if filepath.suffix.lower() == ".txt":
        text = filepath.read_text(encoding="utf-8", errors="ignore")
    elif filepath.suffix.lower() == ".pdf":
        try:
            reader = PyPDF2.PdfReader(str(filepath))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as e:
            print(f"⚠️ Could not read {filepath.name}: {e}")
    return text.strip()

# ==========================================================
# 🔹 Build / update Chroma vector database
# ==========================================================
def ingest_data_to_chroma():
    """Scan the /data folder and index all documents."""
    if not DATA_DIR.exists():
        os.makedirs(DATA_DIR, exist_ok=True)
        print(f"Created empty data folder at {DATA_DIR}")

    # Create local persistent DB
    settings = Settings(
        persist_directory=str(DB_DIR),
        anonymized_telemetry=False,
        is_persistent=True
    )
    client = chromadb.Client(settings)

    # 👇 Create a new collection name every run to avoid dimension conflicts
    collection_name = f"docs_384_{uuid.uuid4().hex[:8]}"
    collection = client.create_collection(name=collection_name)
    print(f"Created fresh Chroma collection: {collection_name}")

    embeddings = SimpleOpenAIEmbeddings()
    doc_counter = 0

    for file in DATA_DIR.glob("*"):
        if file.suffix.lower() not in [".txt", ".pdf"]:
            continue

        text = extract_text_from_file(file)
        if not text:
            continue

        # Split text into smaller chunks for better retrieval
        chunks = [text[i:i + 2000] for i in range(0, len(text), 2000)]
        vectors = embeddings.embed_documents(chunks)
        ids = [f"{file.stem}_{i}" for i in range(len(chunks))]

        collection.add(documents=chunks, embeddings=vectors, ids=ids)
        print(f"Ingested {file.name} ({len(chunks)} chunks)")
        doc_counter += 1

    print(f"Indexed {doc_counter} document(s).")
    return collection

# ==========================================================
# 🔹 Generate answer from retrieved context
# ==========================================================
def generate_prompt(query: str, context: str) -> str:
    return f"""
You are an intelligent assistant.
Use the following context from the user's documents to answer the question accurately.

Context:
{context}

Question:
{query}

Answer in a clear, concise way using only relevant details from the context.
"""

# ==========================================================
# 🔹 RAG Query Logic
# ==========================================================
def run_query(query: str, context: str = None) -> dict:
    """Run a question against the indexed data folder."""
    try:
        collection = ingest_data_to_chroma()  # always re-index cleanly
        chat = SimpleChatOpenAI()

        # Retrieve top 5 relevant chunks
        embeddings = SimpleOpenAIEmbeddings()           # ensure same model as ingestion
        qvec = embeddings.embed_query(query)            # 1536-dim from text-embedding-3-small

        results = collection.query(query_embeddings=[qvec], n_results=5)
        docs = results.get("documents", [[]])[0]
        combined_context = "\n\n".join(docs)

        if context:
            combined_context += f"\n\nAdditional context:\n{context}"

        prompt = generate_prompt(query, combined_context or "No relevant context found.")
        answer = chat.ask(prompt)

        return {"query": query, "answer": answer.strip(), "sources": "[data folder]"}

    except Exception as e:
        import traceback
        print("\nError in run_query:")
        traceback.print_exc()
        return {"query": query, "answer": f"Internal error: {e}", "sources": "None"}

# ==========================================================
# 🔹 CLI Test Harness
# ==========================================================
def main():
    print("🤖 Document Q&A Assistant Ready (data-folder RAG).")
    q = input("Ask a question about your documents: ")
    result = run_query(q)
    print("\n📝 Answer:\n", result["answer"])

if __name__ == "__main__":
    main()
