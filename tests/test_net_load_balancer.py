from net_load_balancer import LoadBalancer
from net_load_balancer.cli import main


def test_round_robin_cycles():
    balancer = LoadBalancer("round_robin")
    picks = [balancer.choose(["a", "b", "c"]) for _ in range(5)]
    assert picks == ["a", "b", "c", "a", "b"]


def test_least_connections():
    balancer = LoadBalancer("least_connections")
    balancer.begin("a")
    balancer.begin("a")
    balancer.begin("b")
    assert balancer.choose(["a", "b"]) == "b"
    balancer.complete("b")
    balancer.complete("a")
    balancer.complete("a")
    state = balancer.stats()
    assert state["a"]["inflight"] == 0


def test_ewma_prefers_fast():
    balancer = LoadBalancer("ewma", ewma_alpha=0.5)
    balancer.complete("slow", latency_ms=200)
    balancer.complete("slow", latency_ms=200)
    balancer.complete("fast", latency_ms=10)
    assert balancer.choose(["slow", "fast"]) == "fast"
    assert balancer.stats()["slow"]["ewma_ms"] == 200


def test_cli(capsys):
    assert main(["--picks", "3", "--json"]) == 0
    assert '"picks"' in capsys.readouterr().out
