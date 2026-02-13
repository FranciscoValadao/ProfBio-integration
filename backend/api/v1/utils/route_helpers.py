from fastapi import HTTPException, Response
from celery.result import AsyncResult
from loguru import logger
from api.v1.schemas.schema import TaskResponse
from services.worker_app import celery_app


def _serializable_result(raw_result):
    """Convert Celery result in something Pydantic can serialize to be sent in a response."""
    try:
        if raw_result is None:
            return None
        if isinstance(raw_result, BaseException):
            return {"error": str(raw_result), "type": type(raw_result).__name__}
        return raw_result
    except Exception as e:
        logger.error(f"Error serializing result: {e}")
        raise HTTPException(status_code=500, detail="Error serializing task result")

async def get_task_result(task_id: str, response: Response) -> TaskResponse:
    """Helper function to retrieve the result of a Celery task by its ID."""
    try:
        result = celery_app.AsyncResult(task_id)
        logger.debug(f"Checking status for task ID: {task_id} | Status: {result.status}")
        match result.status:
            case "STARTED":
                response.status_code = 201  #201 - Accepted but not completed 
            case "SUCCESS":
                response.status_code = 200  #200 - Succeeded, there is content to return
            case "FAILURE":
                response.status_code = 503  #503 - Service Unavailable, task failed
            case "PENDING":
                response.status_code = 204  #204 - No Content, task is pending and has not started yet
            case _:
                response.status_code = 202  #202 - Accepted but not completed

        content = _serializable_result(result.result)
        return TaskResponse(task_id=task_id, status=result.status, result=content)

    except Exception as e:
        logger.error(f"Error retrieving task result | result: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving task result")