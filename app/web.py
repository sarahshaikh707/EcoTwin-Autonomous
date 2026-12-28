from pathlib import Path

from flask import Flask, jsonify, render_template, request

from app.services.simulation_controller import SimulationController


ROOT_DIR = Path(__file__).resolve().parent.parent

app = Flask(
    __name__,
    template_folder=str(ROOT_DIR / "frontend" / "templates"),
    static_folder=str(ROOT_DIR / "frontend" / "static"),
    static_url_path="/static",
)

simulation_controller = SimulationController()


@app.get("/")
def landing():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify({
        "status": "online",
        "application": "EcoTwin Autonomous",
        "service": "web",
    })


@app.get("/api/simulation/status")
def simulation_status():
    return jsonify(simulation_controller.get_snapshot())


@app.post("/api/simulation/start")
def simulation_start():
    payload = request.get_json(silent=True) or {}
    scheduler = payload.get("scheduler", "first_fit")

    try:
        snapshot = simulation_controller.start(scheduler)
        return jsonify(snapshot), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 409


@app.post("/api/simulation/pause")
def simulation_pause():
    try:
        return jsonify(simulation_controller.pause()), 200
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 409


@app.post("/api/simulation/resume")
def simulation_resume():
    try:
        return jsonify(simulation_controller.resume()), 200
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 409


@app.post("/api/simulation/reset")
def simulation_reset():
    try:
        return jsonify(simulation_controller.reset()), 200
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 409


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
