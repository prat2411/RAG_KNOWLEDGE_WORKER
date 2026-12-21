"""Update the search index from the files in data/.

Run:  python ingest.py            (only new or changed files)
      python ingest.py --reset    (rebuild everything)
"""

import sys

from shared.ingest import ingest, reset_index

if __name__ == "__main__":
    print("Updating the index...")
    print(reset_index() if "--reset" in sys.argv else ingest())
