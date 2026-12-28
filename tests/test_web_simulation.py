from dataclasses import replace

import app.web as web

from config.settings import CONFIG
from app.services.simulation_controller import SimulationController


def setup_module():
    web.simulation_controller = SimulationController(
        config=replace(
            CONFIG,
            simulation_time=30,
            task_count=5,
            arrival_mean=1.0,
        ),
        realtime_delay=0.05,
    )


def teardown_module():
    web.simulation_controller.reset()


def test_health_endpoint():
    client = web.app.test_client()

    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "online"


def test_initial_simulation_status():
    client = web.app.test_client()

    response = client.get("/api/simulation/status")

    assert response.status_code == 200
    assert response.get_json()["status"] == "idle"


def test_invalid_scheduler_rejected():
    client = web.app.test_client()

    response = client.post(
        "/api/simulation/start",
        json={"scheduler": "unknown_scheduler"},
    )

    assert response.status_code == 400
    assert "error" in response.get_json()


def test_simulation_api_lifecycle():
    client = web.app.test_client()

    started = client.post(
        "/api/simulation/start",
        json={"scheduler": "best_fit"},
    )

    assert started.status_code == 200
    assert started.get_json()["status"] == "running"

    paused = client.post("/api/simulation/pause")

    assert paused.status_code == 200
    assert paused.get_json()["status"] == "paused"

    resumed = client.post("/api/simulation/resume")

    assert resumed.status_code == 200
    assert resumed.get_json()["status"] == "running"

    reset = client.post("/api/simulation/reset")

    assert reset.status_code == 200
    assert reset.get_json()["status"] == "idle"


def test_dashboard_and_static_assets():
    client = web.app.test_client()

    page = client.get("/")
    assert page.status_code == 200
    assert b'id="live-lab"' in page.data
    assert b"dashboard.js" in page.data

    css = client.get("/static/css/dashboard.css")
    js = client.get("/static/js/dashboard.js")

    assert css.status_code == 200
    assert js.status_code == 200
