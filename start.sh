#!/bin/bash

# Quick startup script for RAG Knowledge Worker

echo ""
echo "================================================"
echo "    RAG Knowledge Worker - Streamlit Frontend"
echo "================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 is not installed"
    echo "Please install Python 3.8+ from https://python.org"
    exit 1
fi

echo "✓ Python found"
echo ""

# Check if streamlit is installed
python3 -c "import streamlit" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    echo "✓ Dependencies installed"
    echo ""
fi

# Check if rag_store.json exists
if [ ! -f "rag_store.json" ]; then
    echo "Building knowledge store..."
    python3 ingest.py
    echo "✓ Knowledge store built"
    echo ""
fi

# Start the app
echo "Starting Streamlit app on http://localhost:8501"
echo "Press Ctrl+C to stop"
echo ""

python3 -m streamlit run frontend/app.py --server.port 8501
