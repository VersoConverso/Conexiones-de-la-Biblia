#!/usr/bin/env python3
"""Servidor local que comprime con gzip como GitHub Pages (para medir con la red lenta).
Uso: python3 gzserver.py RAIZ PUERTO"""
import gzip, os, sys, mimetypes
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

ROOT = os.path.abspath(sys.argv[1]); PORT = int(sys.argv[2])
CACHE = {}
COMP = ('text/', 'application/javascript', 'application/json', 'image/svg+xml', 'application/manifest+json')
mimetypes.add_type('application/manifest+json', '.webmanifest')


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        path = self.path.split('?', 1)[0].split('#', 1)[0]
        if path.endswith('/'):
            path += 'index.html'
        fp = os.path.abspath(os.path.join(ROOT, path.lstrip('/')))
        if not fp.startswith(ROOT) or not os.path.isfile(fp):
            self.send_response(404); self.send_header('Content-Length', '0'); self.end_headers(); return
        ctype = mimetypes.guess_type(fp)[0] or 'application/octet-stream'
        if ctype.startswith('text/'):
            ctype += '; charset=utf-8'
        st = os.stat(fp)
        etag = '"%x-%x"' % (int(st.st_mtime), st.st_size)
        gz = 'gzip' in (self.headers.get('Accept-Encoding') or '') and ctype.startswith(COMP)
        key = (fp, etag, gz)
        if key not in CACHE:
            data = open(fp, 'rb').read()
            CACHE[key] = gzip.compress(data, 6) if gz else data
        body = CACHE[key]
        if self.headers.get('If-None-Match') == etag:
            self.send_response(304); self.send_header('ETag', etag); self.end_headers(); return
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('ETag', etag)
        self.send_header('Cache-Control', 'max-age=600')
        if gz:
            self.send_header('Content-Encoding', 'gzip'); self.send_header('Vary', 'Accept-Encoding')
        self.end_headers()
        self.wfile.write(body)


ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
