#!/usr/bin/env python3
"""kell hard-case fixture: a script that always fails (exit 3), for on_error: continue and error reporting."""
import sys

sys.stdin.read()
sys.stderr.write("hard-case: this script fails on purpose (exit 3)\n")
sys.exit(3)
