"""
What this script does
---------------------
• Queries the RCSB Search API (`/rcsbsearch/v2/query`) to count PDB entries
  mapped to EC top-level classes 1–7 (Oxidoreductases → Translocases).
• Iterates the first-level subclasses for each class (e.g., 1.1, 1.2, …).
• Then queries three special subclasses that do not fit the typical range:
  1.97, 4.98, and 4.99.

Quick start
-----------
1) Python 3.9+ required.
2) Install dependency:
      pip install requests
3) Run

Notes
-----
• Counts are “live” and reflect the current RCSB PDB; they will change over time.
• The function `get_ec_count()` includes simple retry logic with exponential backoff
  on transient failures (timeouts, 5xx, or 429 “Too Many Requests”).
• If you frequently hit 429, re-run later or throttle your own usage (e.g., add
  a `time.sleep` between queries or reduce parallelism if you extend this script).

Extending the script
--------------------
• Deeper EC levels (e.g., 1.1.1.*): adjust the subclass iteration to build the
  query string at the desired depth.
• CSV/JSON output: wrap printed rows and write to a file (e.g., `csv.writer` or `json.dump`).
• Method filters: you can restrict by experimental method (e.g., X-ray only)
  by adding an AND clause on `exptl.method`.
• Date filters: add release/update date constraints if you want a time-boxed count.

Acknowledgments & citation
--------------------------
If you use this script, please cite the associated review and acknowledge the RCSB PDB.

"""

import requests
import time

SEARCH_URL = "https://search.rcsb.org/rcsbsearch/v2/query"

def get_ec_count(ec_code: str, max_retries: int = 3) -> int:
    """
    Query the RCSB Search API for the given EC code and return the total number of matching entries.
    """
    payload = {
        "query": {
            "type": "terminal",
            "service": "text",
            "parameters": {
                "attribute": "rcsb_polymer_entity.rcsb_ec_lineage.id",
                "operator": "exact_match",
                "value": ec_code
            }
        },
        "return_type": "entry",
        "request_options": {"return_counts": True}
    }

    for attempt in range(max_retries):
        try:
            response = requests.post(SEARCH_URL, json=payload, timeout=10)
        except requests.RequestException as e:
            wait = 2 ** attempt
            print(f"[{ec_code}] Request error: {e}. Retrying in {wait}s…")
            time.sleep(wait)
            continue

        # Treat any 2xx as success
        if 200 <= response.status_code < 300:
            if response.status_code == 204:
                return 0
            try:
                return response.json().get("total_count", 0)
            except ValueError:
                print(f"[{ec_code}] Failed to parse JSON response. Returning 0.")
                return 0
        else:
            wait = 2 ** attempt
            print(f"[{ec_code}] HTTP {response.status_code}. Retrying in {wait}s…")
            time.sleep(wait)

    print(f"[{ec_code}] Failed after {max_retries} retries. Returning 0.")
    return 0


def scan_subclasses(ec_class: int, max_sub: int = 99) -> dict:
    """
    Scan first‐level subclasses for a given EC class, i.e. ec_class.1 through ec_class.max_sub.
    Stop scanning when the first subclass returns count == 0.
    Return a dict of { subclass_code: count } for all found subclasses.
    """
    found = {}
    print(f"  Scanning subclasses for EC class {ec_class}...")
    for i in range(1, max_sub + 1):
        code = f"{ec_class}.{i}"
        count = get_ec_count(code)
        if count > 0:
            found[code] = count
            print(f"    Found {code} → {count:,}")
            time.sleep(0.2)  # avoid rate limiting
        else:
            print(f"    {code} not found. Stopping scan for EC class {ec_class}.")
            break

    if not found:
        print(f"    (No first‐level subclasses found for EC class {ec_class}.)")
    return found


def main():
    # 1) Scan EC top‐level classes 1–7 and their subclasses
    for ec in range(1, 8):
        ec_str = str(ec)
        print(f"\n=== EC class {ec_str} ===")
        top_count = get_ec_count(ec_str)
        print(f"  [Top‐level] {ec_str} → {top_count:,} structures")
        scan_subclasses(ec)

    # 2) Finally, query the three special cases
    special_codes = ["1.97", "4.98", "4.99"]
    print("\n=== Special subclasses ===")
    for code in special_codes:
        count = get_ec_count(code)
        print(f"  {code} → {count:,}")


if __name__ == "__main__":
    main()
