# Network & Secure Service Monitor

An educational AI-assisted starter project for monitoring explicitly configured HTTP(S) services you own or have permission to monitor. Uses Python standard library only. It does not scan networks, exploit hosts or require cloud access.

## Features

- Name/address resolution via `socket.getaddrinfo` (uses the operating system resolver).
- TCP connection check on the endpoint's configured port.
- For HTTPS, certificate and hostname validation using the standard TLS trust store; validation is not disabled.
- HTTP status and end-to-end check duration, with CSV logs and local failure alerts.
- Repeated checks at a configurable interval.

## Run locally

Python 3.10+; no packages required.

```sh
python demo.py
python -m unittest -v
```

The offline demo starts a temporary local HTTP service. Expected statuses: `/health` UP (200), `/failure` DOWN (503), unused port DOWN (connection refused). Inspect `output/checks.csv` and `output/alerts.log`.

For your own authorised service (replace the URL):

```sh
python monitor.py http://127.0.0.1:8000 --rounds 3 --interval 5
```

To exercise TLS validation, configure an HTTPS endpoint you own or have permission to monitor with a valid trusted certificate, then run the same command with its HTTPS URL. HTTPS code is included, but live TLS validation has not been tested in the generation environment. This is not a cloud security project or a complete security audit. HTTP redirects may lead to a different endpoint; the recorded DNS/TCP/TLS checks are for the original URL. OS DNS lookup duration is not bounded by the socket timeout.

## Optional Docker

```sh
docker build -t service-monitor .
docker create --name monitor-run service-monitor
docker start -a monitor-run
docker cp monitor-run:/app/output ./docker-output
docker rm monitor-run
```

The container runs as non-root. Docker configuration is supplied but was not executed in the generation environment; test it yourself before claiming container experience.

## Your contribution checklist

- Run the demo and automated tests.
- Add a local endpoint that returns HTTP 404; verify an alert is created.
- Implement a summary that counts UP and DOWN checks and test it.
- Explain DNS resolution, TCP connections, HTTP status codes, TLS certificate verification and the difference between an application error and a connection failure.
- Document what you personally modified and verified before submitting the repository.

Initial code and documentation were generated with AI assistance. Do not claim untested features or work you did not perform.
