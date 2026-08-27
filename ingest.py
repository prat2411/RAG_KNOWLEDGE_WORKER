"""Script to ingest knowledge base into RAG store."""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from shared.ingest import main

if __name__ == "__main__":
    print("📚 Building RAG Knowledge Store...")
    main()
    print("✓ Knowledge store built successfully!")
