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
