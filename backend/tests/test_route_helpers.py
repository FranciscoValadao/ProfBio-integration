import asyncio

import pytest
from fastapi import HTTPException, Response

from api.v1.utils import route_helpers


class _FakeResult:
    def __init__(self, status, result=None):
        self.status = status
        self.result = result


def _run(coro):
    return asyncio.run(coro)


def test_fetch_task_result_status_mappings(monkeypatch):
    cases = [
        ("STARTED", 201, None),
        ("SUCCESS", 200, 10),
        ("FAILURE", 503, ValueError("boom")),
        ("PENDING", 204, None),
        ("UNKNOWN", 202, None),
    ]

    for status, expected_code, result in cases:
        def _fake_async_result(_task_id, _status=status, _result=result):
            return _FakeResult(_status, _result)

        monkeypatch.setattr(route_helpers.celery_app, "AsyncResult", _fake_async_result)

        response = Response()
        task = _run(route_helpers.fetch_task_result("task-1", response))

        assert response.status_code == expected_code
        assert task.task_id == "task-1"
        assert task.status == status

        if status == "FAILURE":
            assert isinstance(task.result, dict)
            assert task.result["error"] == "boom"
            assert task.result["type"] == "ValueError"
        else:
            assert task.result == result


def test_serializable_result_raises_http_exception():
    class _BoomError(Exception):
        def __str__(self):
            raise RuntimeError("stringify failed")

    with pytest.raises(HTTPException) as exc:
        route_helpers._serializable_result(_BoomError("boom"))

    assert exc.value.status_code == 500
    assert exc.value.detail == "Error serializing task result"


def test_fetch_task_result_handles_async_result_error(monkeypatch):
    def _boom(_task_id):
        raise RuntimeError("celery error")

    monkeypatch.setattr(route_helpers.celery_app, "AsyncResult", _boom)

    response = Response()
    with pytest.raises(HTTPException) as exc:
        _run(route_helpers.fetch_task_result("task-1", response))

    assert exc.value.status_code == 500
    assert exc.value.detail == "Error retrieving task result"
