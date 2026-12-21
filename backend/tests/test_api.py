from fastapi.testclient import TestClient

from app.main import app
from app.results import catalog, dashboard_stats

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["ok"] is True


def test_reference_results_are_loaded():
    data = catalog()
    assert data["iomt"]["available"] is True
    dqn = data["iomt"]["methods"]["DQN"]["false_alarms"]["mean"]
    assert abs(dqn - 0.9375) < 1e-3
    tiny = data["reasoning-tiny"]["methods"]["continued_SFT"]["test_accuracy"]["mean"]
    assert abs(tiny - 0.88889) < 1e-3


def test_dashboard_does_not_invent_counts():
    stats = dashboard_stats()
    assert stats["total_experiments"] == 18
    assert stats["fabricated"] is False


def test_nexa_local_french():
    r = client.post("/api/nexa/chat", json={"message": "Explique GRPO", "language": "fr"})
    assert r.status_code == 200
    assert "GRPO" in r.json()["answer"] or "groupe" in r.json()["answer"].lower()


def test_csv_export_contains_measured_header():
    r = client.get("/api/export/csv?task=energy")
    assert r.status_code == 200
    assert "SAC" in r.text
    assert "energy" in r.text


def test_incompatible_algorithm_rejected():
    r = client.post(
        "/api/train/start",
        json={"project": "iomt", "algorithm": "SAC", "timesteps": 64},
    )
    assert r.status_code == 400


def test_iomt_environment_steps_the_original_task():
    started = client.post("/api/env/start", json={"project": "iomt", "seed": 100000, "policy": "fixed"})
    assert started.status_code == 200
    sid = started.json()["id"]
    step = client.post(f"/api/env/{sid}/step", json={})
    assert step.status_code == 200
    body = step.json()
    assert 0 <= body["score"] <= 1
    assert body["threshold"] == 0.55


def test_replay_uses_python_dispatch():
    r = client.get("/api/replay/agents?seed=1&policy=fixed")
    assert r.status_code == 200
    assert len(r.json()["frames"]) == 64


def test_health_is_research_only():
    r = client.get("/api/health")
    assert r.json()["mode_support"] == ["research"]
