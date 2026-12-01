import csv
from http.server import ThreadingHTTPServer
from pathlib import Path
import socket
import tempfile
from threading import Thread
import unittest
from demo import Handler
from monitor import check, monitor


class MonitorTests(unittest.TestCase):
    def test_local_service_and_alert(self):
        with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base = f'http://127.0.0.1:{server.server_port}'
                success = check(base + '/health')
                self.assertEqual((success['status'], success['dns'], success['tcp'], success['http_status']), ('UP', 'OK', 'OK', 200))
                self.assertEqual(success['tls'], 'N/A')
                with tempfile.TemporaryDirectory() as d:
                    monitor([base + '/failure'], d)
                    with open(Path(d) / 'checks.csv') as f:
                        self.assertEqual(next(csv.DictReader(f))['http_status'], '503')
                    self.assertIn('DOWN', (Path(d) / 'alerts.log').read_text())
            finally:
                server.shutdown()
                thread.join()

    def test_closed_port(self):
        with socket.socket() as closed:
            closed.bind(('127.0.0.1', 0))
            result = check(f'http://127.0.0.1:{closed.getsockname()[1]}')
            self.assertEqual(result['status'], 'DOWN')
            self.assertEqual(result['dns'], 'OK')
            self.assertEqual(result['tcp'], 'FAIL')

    def test_invalid_url(self):
        with self.assertRaises(ValueError):
            check('ftp://localhost')


if __name__ == '__main__':
    unittest.main()
