from fastapi import APIRouter, Depends, HTTPException, Response
from celery.result import AsyncResult
from loguru import logger
from api.v1.schemas.schema import AddRequest, EnqueuedResponse, MessageResponse, TaskResponse
from services.worker_app import celery_app
from api.v1.utils.route_helpers import get_task_result

router = APIRouter()

################################    GENERAL   #################################
@router.get("/ping", response_model=MessageResponse, status_code=200)
async def ping():
    """Endpoint to check if the API is responsive. 
    Returns 'pong' if successful."""
    logger.debug("Ping Received")
    return MessageResponse(content={"message": "pong"})


################################  ASYNC TASKS  #################################

@router.post("/add", response_model=EnqueuedResponse, status_code=202)
async def add(request: AddRequest):
    """Endpoint to check if creating an async task is working. 
    Accepts two integers and returns a task ID and status."""
    logger.debug(f"Enqueueing add task with params: {request.param1}, {request.param2}")
    task = celery_app.send_task("backend.add", 
                                args=[request.model_dump()],
                                queue="default",
                                routing_key="default",
                                exchange="default",
                                retry=True,
                                countdown=0)
    task_id = task.id
    return EnqueuedResponse(task_id=task_id, status="enqueued")

@router.get("/add/{task_id}", response_model=TaskResponse, status_code=200)
async def get_task_result(task_id: str, response: Response):
    """Endpoint to test retrieving the result of an async task by its ID. 
    Returns the task status and result if completed."""
    try:
        logger.debug(f"Retrieving result for task ID: {task_id}")
        task_result: TaskResponse = get_task_result(task_id, response)
        return task_result
    except Exception as e:
        logger.error(f"Error | ADD task result: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error while retrieving task result")
    