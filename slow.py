#!/usr/bin/env python3
"""kell hard-case fixture: a long step. Sleeps `seconds` (input, default 900), writing a heartbeat to stderr."""
import json
import sys
import time

data = json.load(sys.stdin)
try:
    seconds = int(str(data.get("seconds") or 900).strip())
except ValueError:
    seconds = 900
start = time.time()
while time.time() - start < seconds:
    time.sleep(min(30, seconds - (time.time() - start)))
    sys.stderr.write(f"still working: {int(time.time() - start)} s\n")
    sys.stderr.flush()
print(json.dumps({"slept_seconds": int(time.time() - start)}))
