import sys

from shared.ingest import ingest, reset_index

if __name__ == "__main__":
    print("Updating the index...")
    print(reset_index() if "--reset" in sys.argv else ingest())
