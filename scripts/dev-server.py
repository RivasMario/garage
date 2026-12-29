#!/usr/bin/env python3
"""Threaded no-cache local dev server for the garage app.

Usage:
    python scripts/dev-server.py [port]          # default: http://127.0.0.1:8000

Uses ThreadingHTTPServer so parallel ES-module imports never drop, and sends
Cache-Control: no-store so browser refreshes always load fresh JS and data.
"""
import http.server
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()


class ThreadedServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    with ThreadedServer(('127.0.0.1', port), NoCacheHandler) as httpd:
        print(f'Serving {ROOT} at http://127.0.0.1:{port} (threaded, no-cache)', flush=True)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
