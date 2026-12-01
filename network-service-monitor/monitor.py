"""Monitor explicitly configured, authorised HTTP(S) endpoints."""
import argparse
import csv
import json
import socket
import ssl
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen, Request
from urllib.error import HTTPError


def check(url, timeout=3):
    parsed = urlsplit(url)
    if parsed.scheme not in ('http', 'https') or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError('Use an HTTP(S) URL without embedded credentials')
    host = parsed.hostname
    port = parsed.port or (443 if parsed.scheme == 'https' else 80)
    start = time.perf_counter()
    result = {'timestamp': datetime.now(timezone.utc).isoformat(), 'url': url,
              'dns': 'FAIL', 'tcp': 'NOT_RUN', 'tls': 'NOT_RUN' if parsed.scheme == 'https' else 'N/A',
              'http_status': '', 'latency_ms': '', 'status': 'DOWN', 'error': ''}
    try:
        socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        result['dns'] = 'OK'
        result['tcp'] = 'FAIL'
        with socket.create_connection((host, port), timeout=timeout) as connection:
            result['tcp'] = 'OK'
            if parsed.scheme == 'https':
                context = ssl.create_default_context()
                with context.wrap_socket(connection, server_hostname=host):
                    result['tls'] = 'VERIFIED'
        request = Request(url, headers={'User-Agent': 'EducationalServiceMonitor/1.0'})
        try:
            with urlopen(request, timeout=timeout, context=ssl.create_default_context()) as response:
                result['http_status'] = response.status
        except HTTPError as exc:
            result['http_status'] = exc.code
            raise
        result['status'] = 'UP' if 200 <= result['http_status'] < 400 else 'DOWN'
    except (OSError, ValueError) as exc:
        result['error'] = str(exc)
        if result['tcp'] == 'OK' and result['tls'] == 'NOT_RUN':
            result['tls'] = 'FAIL'
    finally:
        result['latency_ms'] = round((time.perf_counter() - start) * 1000, 2)
    return result


def monitor(urls, output, timeout=3, rounds=1, interval=5):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    path = output / 'checks.csv'
    for i in range(rounds):
        for url in urls:
            result = check(url, timeout)
            with path.open('a', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=list(result))
                if f.tell() == 0:
                    writer.writeheader()
                writer.writerow(result)
            print(json.dumps(result), flush=True)
            if result['status'] == 'DOWN':
                with (output / 'alerts.log').open('a', encoding='utf-8') as f:
                    f.write(f"{result['timestamp']} DOWN {url}: {result['error']}\n")
        if i + 1 < rounds:
            time.sleep(interval)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('urls', nargs='+', help='Only endpoints you own or are authorised to monitor')
    parser.add_argument('--output', default='output')
    parser.add_argument('--timeout', type=float, default=3)
    parser.add_argument('--rounds', type=int, default=1)
    parser.add_argument('--interval', type=float, default=5)
    args = parser.parse_args()
    if args.timeout <= 0 or args.rounds < 1 or args.interval < 1:
        parser.error('Positive timeout/rounds and interval of at least one second required')
    monitor(args.urls, args.output, args.timeout, args.rounds, args.interval)
