#!/usr/bin/env python3
"""Threaded no-cache local dev server for the garage app (Windows, Fedora/Linux, macOS).

Usage:
    python3 scripts/dev-server.py                      # http://127.0.0.1:8000
    python3 scripts/dev-server.py 8080                 # http://127.0.0.1:8080
    python3 scripts/dev-server.py --lan                # http://0.0.0.0:8000 (Tailscale / phone access)
    python3 scripts/dev-server.py --host 0.0.0.0 --port 8080

Uses ThreadingHTTPServer so parallel ES-module imports never drop, and sends
Cache-Control: no-store so browser refreshes always load fresh JS and data.
"""
import argparse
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
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('port_pos', nargs='?', type=int, help='Optional positional port (default: 8000)')
    ap.add_argument('--host', default='127.0.0.1', help='Bind address (default: 127.0.0.1)')
    ap.add_argument('--port', type=int, default=None, help='Port number (default: 8000)')
    ap.add_argument('--lan', action='store_true', help='Bind 0.0.0.0 for LAN / Tailscale phone access')
    args = ap.parse_args()

    host = '0.0.0.0' if args.lan else args.host
    port = args.port if args.port is not None else (args.port_pos if args.port_pos is not None else 8000)

    with ThreadedServer((host, port), NoCacheHandler) as httpd:
        print(f'Serving {ROOT} at http://{host}:{port} (threaded, no-cache)', flush=True)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
