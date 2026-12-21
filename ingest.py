"""Run this to build the search index:  python ingest.py"""

from shared.ingest import ingest

if __name__ == "__main__":
    print("Building the index...")
    print("Done:", ingest(), "chunks")
