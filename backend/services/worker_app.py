import os
import time
from celery import Celery
from dotenv import load_dotenv
from loguru import logger
load_dotenv()

broker_url = os.getenv("CELERY_BROKER_URL", "ampq://guest:guest@localhost:5672//")
result_backend = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

celery_app = Celery("worker", broker=broker_url, backend=result_backend)

celery_app.config_from_object("celeryconfig")

@celery_app.task(name="backend.add", bind=True)
def add(self, x, y):  
    """A simple task to add two numbers. 
    This is a placeholder for more complex tasks."""
    logger.debug(f"Adding {x} and {y}")
    time.sleep(50)  # Simulate a time-consuming task
    return x + y