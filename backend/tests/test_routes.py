import asyncio
import sys
import os


from fastapi.testclient import TestClient

from app import create_app
from api.v1.router import routes
from api.v1.schemas.schema import TaskResponse


def _client(raise_server_exceptions=True):
    app = create_app()
    return TestClient(app, raise_server_exceptions=raise_server_exceptions)


def test_ping_returns_pong():
    client = _client()
    response = client.get("/v1/ping")

    assert response.status_code == 200
    assert response.json() == {"content": {"message": "pong"}}


def test_ping_handles_exception(monkeypatch):
    def _boom(*_args, **_kwargs):
        raise RuntimeError("logger failed")

    monkeypatch.setattr(routes.logger, "debug", _boom)

    client = _client(raise_server_exceptions=False)
    response = client.get("/v1/ping")

    assert response.status_code == 500
    if response.content:
        assert response.json() == {"detail": "Internal Server Error"}


def test_add_enqueues_task(monkeypatch):
    calls = {}

    class _FakeTask:
        id = "task-123"

    def _fake_send_task(name, args, queue, routing_key, exchange, retry, countdown):
        calls["name"] = name
        calls["args"] = args
        calls["queue"] = queue
        calls["routing_key"] = routing_key
        calls["exchange"] = exchange
        calls["retry"] = retry
        calls["countdown"] = countdown
        return _FakeTask()

    monkeypatch.setattr(routes.celery_app, "send_task", _fake_send_task)

    client = _client()
    response = client.post("/v1/add", json={"param1": 2, "param2": 3})

    assert response.status_code == 202
    assert response.json() == {"task_id": "task-123", "status": "enqueued"}
    assert calls["name"] == "backend.add"
    assert calls["args"] == [{"param1": 2, "param2": 3}]


def test_add_handles_exception(monkeypatch):
    def _boom(*_args, **_kwargs):
        raise RuntimeError("celery down")

    monkeypatch.setattr(routes.celery_app, "send_task", _boom)

    client = _client(raise_server_exceptions=False)
    response = client.post("/v1/add", json={"param1": 2, "param2": 3})

    assert response.status_code == 500
    if response.content:
        assert response.json() == {"detail": "Internal Server Error"}


def test_add_task_result_endpoint(monkeypatch):
    async def _fake_get_task_result(task_id, response):
        response.status_code = 200
        return TaskResponse(task_id=task_id, status="SUCCESS", result=5)

    monkeypatch.setattr(routes, "fetch_task_result", _fake_get_task_result)

    client = _client()
    response = client.get("/v1/add/task-xyz")

    assert response.status_code == 200
    assert response.json() == {"task_id": "task-xyz", "status": "SUCCESS", "result": 5}


def test_add_task_result_handles_exception(monkeypatch):
    async def _boom(*_args, **_kwargs):
        raise RuntimeError("result failure")

    monkeypatch.setattr(routes, "fetch_task_result", _boom)

    client = _client(raise_server_exceptions=False)
    response = client.get("/v1/add/task-xyz")

    assert response.status_code == 500
    if response.content:
        assert response.json() == {"detail": "Internal Server Error while retrieving task result"}
