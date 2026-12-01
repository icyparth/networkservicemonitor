"""Run an offline demonstration with a local HTTP server and a closed port."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import socket
from threading import Thread
from monitor import monitor


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200 if self.path == '/health' else 503)
        self.end_headers()
        self.wfile.write(b'local demonstration')

    def log_message(self, *args):
        pass


if __name__ == '__main__':
    with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f'http://127.0.0.1:{server.server_port}'
            with socket.socket() as closed:
                closed.bind(('127.0.0.1', 0))
                unavailable = f'http://127.0.0.1:{closed.getsockname()[1]}'
                monitor([base + '/health', base + '/failure', unavailable], 'output')
        finally:
            server.shutdown()
            thread.join()
