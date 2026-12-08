"""Smoke tests for the local infrastructure started by `make up`.

They use only the standard library, so they work before any service code exists.
Run with `make test-integration`.
"""

import os
import socket
import urllib.request

import pytest

pytestmark = pytest.mark.integration

HOST = os.getenv("HELIX_HOST", "localhost")


def _tcp_open(port: int) -> bool:
    try:
        with socket.create_connection((HOST, port), timeout=3):
            return True
    except OSError:
        return False


def test_postgres_accepts_connections() -> None:
    assert _tcp_open(int(os.getenv("POSTGRES_PORT", "5432")))


def test_redis_answers_ping() -> None:
    with socket.create_connection((HOST, int(os.getenv("REDIS_PORT", "6379"))), timeout=3) as s:
        s.sendall(b"PING\r\n")
        assert s.recv(16).startswith(b"+PONG")


def test_redpanda_kafka_port_open() -> None:
    assert _tcp_open(int(os.getenv("KAFKA_PORT", "19092")))


def test_redpanda_reports_ready() -> None:
    url = f"http://{HOST}:{os.getenv('REDPANDA_ADMIN_PORT', '19644')}/v1/status/ready"
    with urllib.request.urlopen(url, timeout=3) as response:
        assert response.status == 200
