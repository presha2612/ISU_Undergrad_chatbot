import os
import base64
import json
import sys
from datetime import datetime
from flask import Flask, render_template, request, jsonify
import PyPDF2
import tempfile
import traceback

# ----------------------------------------------------------
# Import project configuration
# ----------------------------------------------------------
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config

# ----------------------------------------------------------
# Try importing RAG components
# ----------------------------------------------------------
try:
    from rag_app import run_query
    RAG_AVAILABLE = True
except Exception as e:
    print(f"Warning: Could not import RAG components: {e}")
    RAG_AVAILABLE = False

    def run_query(query, context=None):
        return {
            "answer": "RAG functionality is currently unavailable due to dependency issues. Please contact your administrator.",
            "sources": "No sources available"
        }

# ----------------------------------------------------------
# Flask app configuration
# ----------------------------------------------------------
app = Flask(__name__)
app.config.from_object(Config)
app.config["SECRET_KEY"] = Config.SECRET_KEY
app.config["PERMANENT_SESSION_LIFETIME"] = 3600  # 1 hour

# ----------------------------------------------------------
# Search history utilities
# ----------------------------------------------------------
def _get_history_file_path():
    """Find or create a writable location for search history."""
    candidates = [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "search_history.json"),
        os.path.join(tempfile.gettempdir(), "wesco_search_history.json"),
        os.path.join(os.path.expanduser("~"), ".wescochatbot", "search_history.json"),
    ]

    for path in candidates:
        parent = os.path.dirname(path)
        try:
            os.makedirs(parent, exist_ok=True)
            with open(path, "a", encoding="utf-8"):
                pass
            return path
        except Exception:
            continue
    print("⚠️ No writable location found for search history; using memory only.")
    return None


HISTORY_FILE = _get_history_file_path()

def load_search_history():
    if not HISTORY_FILE or not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_search_history(history):
    if not HISTORY_FILE:
        return
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"⚠️ Error saving history: {e}")

recent_searches = []
chats = []
search_history = load_search_history()

# ----------------------------------------------------------
# Background image loader
# ----------------------------------------------------------
def load_background_image():
    possible_paths = [
        os.path.join(app.root_path, "static", "images", "background_image.jpg"),
        os.path.join(app.root_path, "additional_files", "background_image.jpg"),
        os.path.join(os.path.dirname(app.root_path), "src", "additional_files", "background_image.jpg"),
    ]
    for image_path in possible_paths:
        if os.path.exists(image_path):
            try:
                with open(image_path, "rb") as f:
                    return base64.b64encode(f.read()).decode("utf-8")
            except Exception as e:
                print(f"Error loading background image from {image_path}: {e}")
    return ""

# ----------------------------------------------------------
# Flask routes
# ----------------------------------------------------------
@app.route("/")
def home():
    """Render the main chat interface."""
    return render_template("index.html", recent_searches=recent_searches, chats=chats)

@app.route("/ask", methods=["POST"])
def ask():
    """Handle chat queries with optional PDF upload."""
    try:
        user_query = request.form.get("user_query")
        pdf_file = request.files.get("pdf_file")

        if not user_query:
            return jsonify({"error": "Query cannot be empty"}), 400

        if not RAG_AVAILABLE:
            return jsonify({
                "final_answer": "RAG functionality is currently unavailable due to dependency issues."
            })

        # Extract text if PDF uploaded
        if pdf_file:
            try:
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                pdf_text = "\n".join(page.extract_text() or "" for page in pdf_reader.pages)
                if not pdf_text.strip():
                    return jsonify({"error": "Could not extract text from PDF."}), 400
                result = run_query(user_query, context=pdf_text)
            except Exception as pdf_error:
                print("PDF processing error:")
                traceback.print_exc()
                return jsonify({"error": f"PDF processing failed: {pdf_error}"}), 400
        else:
            result = run_query(user_query)

        # Handle RAG results
        answer = result.get("answer", "No answer returned.")
        entry = {"question": user_query, "answer": answer}

        if len(recent_searches) >= 5:
            recent_searches.pop(0)
        recent_searches.append({"question": user_query})

        if len(chats) >= 5:
            chats.pop(0)
        chats.append(entry)

        history_entry = {
            "question": user_query,
            "answer": answer,
            "timestamp": datetime.now().isoformat(),
        }
        search_history.insert(0, history_entry)
        if len(search_history) > 50:
            search_history[:] = search_history[:50]

        save_search_history(search_history)
        return jsonify({"final_answer": answer})

    except Exception as e:
        print("\n=== INTERNAL SERVER ERROR TRACEBACK ===")
        traceback.print_exc()
        print("========================================\n")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route("/history", methods=["GET"])
def get_history():
    """Return the stored search history."""
    return jsonify(search_history)

@app.route("/history", methods=["DELETE"])
def clear_history():
    """Clear stored search history."""
    global search_history
    search_history = []
    save_search_history(search_history)
    return jsonify({"message": "History cleared successfully"})

@app.route("/health")
def health_check():
    """Simple health check endpoint."""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "rag_available": RAG_AVAILABLE
    })

# ----------------------------------------------------------
# Run Flask app
# ----------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
