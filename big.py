#!/usr/bin/env python3
"""kell hard-case fixture: outputs at and past kell's documented limits.

- stdout: ~300 KB of JSON (the contract says up to 200 KB), so what happens past the limit is visible.
- /out/big_7mb.bin  (under the 8 MB per-file limit: must arrive whole)
- /out/big_9mb.bin  (over it: must be reported, not silently dropped)
- /out/long_text.md (~1.5 MB of Markdown: a large text file a viewer must still open)
"""
import json
import os
import sys

json.load(sys.stdin)
out = os.environ.get("KELL_OUTPUT_DIR", "/out")
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "big_7mb.bin"), "wb") as f:
    f.write(os.urandom(7 * 1024 * 1024))
with open(os.path.join(out, "big_9mb.bin"), "wb") as f:
    f.write(os.urandom(9 * 1024 * 1024))
with open(os.path.join(out, "long_text.md"), "w", encoding="utf-8") as f:
    f.write("# A long document\n\n")
    for i in range(20000):
        f.write(f"Line {i}: the quick brown fox jumps over the lazy dog, again and again.\n")
rows = [{"i": i, "text": "x" * 280} for i in range(1000)]
print(json.dumps({"rows": rows, "count": len(rows), "note": "about 300 KB of stdout"}))
