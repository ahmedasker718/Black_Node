import os
import socket
import subprocess
import time
import sys
import json
import shutil

import pytest

from backend.agents.core_agent import CoreAgent


def is_port_open(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=1):
            return True
    except Exception:
        return False


def _docker_compose_cmd():
    # Prefer `docker compose` if available (modern), else fallback to `docker-compose`
    if shutil.which("docker"):
        # check if 'docker compose' works
        try:
            subprocess.run(["docker", "compose", "version"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return ["docker", "compose"]
        except Exception:
            pass
    if shutil.which("docker-compose"):
        return ["docker-compose"]
    return None


@pytest.mark.e2e
def test_rabbitmq_consumer_end_to_end(tmp_path):
    """Start RabbitMQ via docker-compose, run the consumer, publish a task and verify processing.

    This test requires Docker (and docker-compose) available on the host where tests run.
    If Docker is not available the test will be skipped.
    """

    dc = _docker_compose_cmd()
    if dc is None:
        pytest.skip("Docker or docker-compose not available: skipping e2e RabbitMQ test")

    # Start the full stack (all services) for a more production-like test
    try:
        subprocess.run(dc + ["-f", os.path.join(os.getcwd(), "docker-compose.yml"), "up", "-d"], check=True)
    except subprocess.CalledProcessError:
        pytest.skip("Failed to start services via docker-compose; skipping e2e test")

    # Wait for RabbitMQ port to be open
    host = "localhost"
    port = 5672
    timeout = 30
    start = time.time()
    while not is_port_open(host, port):
        if time.time() - start > timeout:
            # cleanup and fail
            subprocess.run(dc + ["-f", os.path.join(os.getcwd(), "docker-compose.yml"), "down"])
            pytest.skip("RabbitMQ did not become available in time; skipping e2e test")
        time.sleep(0.5)

    # Optionally, wait for backend API to be up (port 8000)
    backend_port = 8000
    backend_timeout = 30
    backend_start = time.time()
    while not is_port_open(host, backend_port):
        if time.time() - backend_start > backend_timeout:
            subprocess.run(dc + ["-f", os.path.join(os.getcwd(), "docker-compose.yml"), "down"])
            pytest.skip("Backend API did not become available in time; skipping e2e test")
        time.sleep(0.5)

    # Start the consumer in a subprocess, capture stdout to a temp file
    log_file = tmp_path / "consumer.log"
    consumer_proc = subprocess.Popen([sys.executable, os.path.join("backend", "rabbitmq_consumer.py")], stdout=open(log_file, "wb"), stderr=subprocess.STDOUT, env=os.environ.copy())

    try:
        # Give consumer a moment to connect
        time.sleep(2)

        # Publish a sample task via CoreAgent
        ca = CoreAgent(rabbitmq_host="localhost")
        task = {"task_name": "Create login API E2E", "details": {"language": "python"}, "spec": {"title": "Create login API"}}
        res = ca.execute_task(task)
        assert res["published"] is True, f"Publish failed: {res.get('error')}"

        # Wait for consumer to process and write to log
        processed = False
        deadline = time.time() + 15
        while time.time() < deadline:
            with open(log_file, "rb") as f:
                data = f.read().decode(errors="ignore")
                if "Processed message result" in data or "dispatched_to" in data:
                    processed = True
                    break
            time.sleep(0.5)

        assert processed, "Consumer did not process the message in time; check consumer logs"

    finally:
        # Teardown: stop consumer and docker-compose
        try:
            consumer_proc.terminate()
            consumer_proc.wait(timeout=5)
        except Exception:
            consumer_proc.kill()

        subprocess.run(dc + ["-f", os.path.join(os.getcwd(), "docker-compose.yml"), "down"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
