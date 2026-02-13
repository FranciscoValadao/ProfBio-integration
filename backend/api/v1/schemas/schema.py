from pydantic import BaseModel, Field, model_validator, field_validator
from typing import Any

import os
from dotenv import load_dotenv

load_dotenv()
ALLOWED_CTYPES = os.getenv("allowed_content_file_list", None)



############################ REQUEST MODELS ##################################
class AddRequest(BaseModel):
    param1:int = Field(..., description="First parameter to add")
    param2:int = Field(..., description="Second parameter to add")

class TaskRequest(BaseModel):
    task_id: str = Field(..., description="ID of the task to retrieve results")
    
############################ RESPONSE MODELS ##################################
class MessageResponse(BaseModel):
    content: dict = Field(..., description="Message content")

class EnqueuedResponse(BaseModel):
    task_id: str = Field(..., description="ID of the enqueued task")
    status: str = Field(..., description="Status of the enqueued task")
    
class TaskResponse(BaseModel):
    task_id: str = Field(..., description="ID of the task")
    status: str = Field(..., description="Status of the task")
    result: Any = Field(None, description="Result of the task if completed")
    
