"""Pluggable L7 load balancer: round-robin, least-connections, EWMA."""

from __future__ import annotations

import random
import time


class LoadBalancer:
    def __init__(self, strategy="round_robin", weights=None, ewma_alpha=0.2, clock=time.monotonic):
        if strategy not in {"round_robin", "least_connections", "ewma", "weighted_random"}:
            raise ValueError(f"unknown strategy: {strategy}")
        self.strategy = strategy
        self.weights = {str(k): float(v) for k, v in (weights or {}).items()}
        self.ewma_alpha = float(ewma_alpha)
        self.clock = clock
        self._rr = {}
        self._inflight = {}
        self._ewma = {}
        self._rng = random.Random(42)

    def _healthy(self, candidates):
        return [c for c in candidates or []]

    def choose(self, candidates, key=None):
        pool = self._healthy(candidates)
        if not pool:
            return None
        pool = [str(p) for p in pool]
        if self.strategy == "round_robin":
            slot = key or ""
            index = self._rr.get(slot, 0)
            chosen = pool[index % len(pool)]
            self._rr[slot] = index + 1
            return chosen
        if self.strategy == "least_connections":
            return min(
                pool, key=lambda p: (self._inflight.get(p, 0), self.weights.get(p, 1.0) * -1)
            )
        if self.strategy == "ewma":
            return min(pool, key=lambda p: self._ewma.get(p, 0.0))
        total = sum(self.weights.get(p, 1.0) for p in pool)
        pick = self._rng.uniform(0, total)
        cumulative = 0.0
        for upstream in pool:
            cumulative += self.weights.get(upstream, 1.0)
            if pick <= cumulative:
                return upstream
        return pool[-1]

    def begin(self, upstream):
        upstream = str(upstream)
        self._inflight[upstream] = self._inflight.get(upstream, 0) + 1
        return self.clock()

    def complete(self, upstream, started_at=None, latency_ms=None, success=True):
        upstream = str(upstream)
        self._inflight[upstream] = max(0, self._inflight.get(upstream, 0) - 1)
        if latency_ms is None and started_at is not None:
            latency_ms = (self.clock() - started_at) * 1000
        if latency_ms is not None:
            previous = self._ewma.get(upstream)
            if previous is None:
                self._ewma[upstream] = float(latency_ms)
            else:
                self._ewma[upstream] = (
                    self.ewma_alpha * float(latency_ms) + (1 - self.ewma_alpha) * previous
                )
        return {
            "upstream": upstream,
            "inflight": self._inflight[upstream],
            "ewma_ms": self._ewma.get(upstream),
        }

    def stats(self):
        return {
            name: {"inflight": self._inflight.get(name, 0), "ewma_ms": self._ewma.get(name)}
            for name in sorted(set(self._inflight) | set(self._ewma))
        }
