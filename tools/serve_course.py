#!/usr/bin/env python3
"""Serve this course only on the local computer. Ctrl-C stops it."""
import functools
import http.server
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

if __name__ == '__main__':
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    with http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        print(json.dumps({'url': f'http://127.0.0.1:{server.server_port}/', 'directory': str(ROOT)}), flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
