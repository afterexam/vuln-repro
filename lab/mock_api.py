import json
from http.server import BaseHTTPRequestHandler, HTTPServer
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path.startswith('/api/v2/project/'):
            self._send({"id": "proj-123", "organization_id": "org-1"})
        elif self.path.startswith('/api/v2/projects/proj-123/pipeline-definitions'):
            self._send({"items": [{"id": "def-1", "name": "build"}]})
        else:
            self._send({}, 404)
    def do_POST(self):
        n = int(self.headers.get('Content-Length', 0))
        raw = self.rfile.read(n).decode('utf-8', 'replace')
        if self.path.endswith('/pipeline/run'):
            open('/tmp/lab/evidence/runPipeline_body.json', 'w').write(raw)
            self._send({"number": 101})
        else:
            self._send({}, 404)
HTTPServer(('127.0.0.1', 9443), H).serve_forever()
