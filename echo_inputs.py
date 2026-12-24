#!/usr/bin/env python3
"""kell hard-case fixture: report exactly what reached this step (keys, types, sizes, a short preview of each).

Used after nesting, sweeps and parallel branches to check the data flow: every value a step should see is listed.
"""
import json
import sys

data = json.load(sys.stdin)


def describe(v):
    if isinstance(v, (dict, list)):
        text = json.dumps(v, ensure_ascii=False)
    else:
        text = str(v)
    return {"type": type(v).__name__, "chars": len(text), "preview": text[:120]}


print(json.dumps({"received": {k: describe(v) for k, v in sorted(data.items())}, "count": len(data)},
                 ensure_ascii=False))
