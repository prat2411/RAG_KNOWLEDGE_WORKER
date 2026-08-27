"""Flask backend API for RAG Knowledge Worker."""

from flask import Flask, request, jsonify
from flask_cors import CORS
from shared.rag_logic import RAGAnswerer
from shared.config import FLASK_PORT

app = Flask(__name__)
CORS(app)

# Initialize RAG answerer
answerer = RAGAnswerer()


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok", "message": "RAG API is running"})


@app.route("/api/ask", methods=["POST"])
def ask_question():
    """Process a question and return RAG answer with sources."""
    try:
        data = request.get_json()
        question = data.get("question", "").strip()
        
        if not question:
            return jsonify({"error": "Question is required"}), 400
        
        result = answerer.answer_question(question)
        
        return jsonify({
            "success": True,
            "data": {
                "answer": result["answer"],
                "sources": result["sources"],
                "context_docs": result["context_docs"]
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/api/sources", methods=["GET"])
def get_sources():
    """Get list of all available sources."""
    try:
        sources = set()
        for chunk in answerer.chunks:
            sources.add(chunk.get("source", "Unknown"))
        
        return jsonify({
            "success": True,
            "data": {
                "sources": sorted(list(sources)),
                "count": len(sources)
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/api/stats", methods=["GET"])
def get_stats():
    """Get knowledge base statistics."""
    try:
        return jsonify({
            "success": True,
            "data": {
                "total_chunks": len(answerer.chunks),
                "unique_sources": len(set(c.get("source", "") for c in answerer.chunks))
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=FLASK_PORT,
        debug=False
    )
