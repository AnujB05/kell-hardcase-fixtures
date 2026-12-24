# kell hard-case fixtures

Small, harmless scripts used by kell's hard-case test suite: private test procedures that try to break the runner
(nesting, sweeps, every script language, every output file type, outputs past the size limits, failures, long steps).

Each script reads its step's inputs as JSON on stdin and writes its result to stdout, plus files to
`$KELL_OUTPUT_DIR` (default `/out`). Standard library only.

| Script | What it does |
| --- | --- |
| `files_py.py` | writes a PDF, PNG, CSV, JSON, HTML, Markdown, DOCX and (with python-pptx) PPTX; reports the type of each input |
| `transform.js` | JavaScript: finds the lists in its inputs and returns them sorted |
| `count.sh` | shell: counts the bytes and words it was given, writes a text report |
| `big.py` | outputs past the limits: ~300 KB stdout, a 7 MB and a 9 MB file, a 1.5 MB Markdown file |
| `fail.py` | always exits 3 (error reporting, `on_error: continue`) |
| `slow.py` | sleeps `seconds` (default 900) with a heartbeat (long steps) |
| `echo_inputs.py` | lists every key it received with its type and a preview (data-flow checks) |
