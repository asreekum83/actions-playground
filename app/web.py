"""A small web API around app/version.py, so the app can run as a service
(in Docker, on EC2 or on EKS).

Endpoints:
  GET /                           -> web page: running version, commit, environment, server + a bump form
  GET /health                    -> {"status": "ok"}        (for load balancers / Kubernetes probes)
  GET /version                    -> which build is running  (app, version, commit)
  GET /bump?v=1.4.2&part=minor    -> {"result": "1.5.0"}     (uses app/version.py)

Run it locally:   python -m app.web          (then open http://localhost:8080/health)
In the container: gunicorn serves "app.web:app" on port 8080.
"""

import os
import socket

from flask import Flask, jsonify, render_template, request

from app.version import bump

app = Flask(__name__)


def build_info():
    """Which build is running and where. Values come from env vars set in the image / at deploy time."""
    return {
        "app_name": os.environ.get("APP_NAME", "version-tool"),
        "version": os.environ.get("APP_VERSION", "dev"),
        "commit": os.environ.get("GIT_SHA", "unknown"),
        "environment": os.environ.get("APP_ENV", "local"),   # staging / production, set at deploy time
        "hostname": socket.gethostname(),                    # container ID in Docker, pod name in Kubernetes
    }


@app.get("/")
def index():
    return render_template("index.html", **build_info())


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/version")
def version():
    # These values are baked into the image at build time (see the Dockerfile),
    # so you can always ask a running container exactly which build it is.
    info = build_info()
    return jsonify(
        app=info["app_name"],
        version=info["version"],
        commit=info["commit"],
        environment=info["environment"],
        hostname=info["hostname"],
    )


@app.get("/bump")
def bump_version():
    v = request.args.get("v", "")
    part = request.args.get("part", "patch")
    try:
        return jsonify(input=v, part=part, result=bump(v, part))
    except ValueError as err:
        return jsonify(error=str(err)), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8080")))
