# net-load-balancer

Pluggable L7 load balancer implementing round-robin, least-connections, EWMA latency, and weighted-random strategies. A Python package for networking, protocols, proxies, and parsers that runs locally, with a test suite designed to pass completely offline.

## Problem

Different workloads want different balancing: plain RR for stateless replicas, least-connections for long-lived sockets, EWMA when downstream latency varies. This balancer switches by strategy name.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Demo round-robin picks:

```bash
net-load-balancer --strategy round_robin --picks 6 --json
```

3. EWMA strategy:

```bash
net-load-balancer --strategy ewma --upstreams web-1,web-2
```

## Architecture

`begin`/`complete` track in-flight counts and EWMA latency (alpha-blended); `choose` applies the active strategy over the healthy candidate list. Weighted random uses a seeded RNG for reproducible picks in tests.

## Usage

```python
from net_load_balancer import LoadBalancer

lb = LoadBalancer("ewma")
upstream = lb.choose(["a", "b"])
lb.complete(upstream, latency_ms=42)
```

CLI flags: `--strategy`, `--upstreams LIST`, `--picks`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
