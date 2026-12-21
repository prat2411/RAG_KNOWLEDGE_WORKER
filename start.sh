#!/bin/bash
# Installs the packages if needed, then starts the web UI.
python3 -c "import streamlit, chromadb, fastembed" 2>/dev/null || pip install -r requirements.txt
python3 run_frontend.py
