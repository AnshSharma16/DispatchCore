import asyncio
import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.api.routes.notifications import router as notification_router
from app.tasks.recovery_worker import recovery_worker


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

@asynccontextmanager
async def lifespan(app: FastAPI):

    recovery_task = asyncio.create_task(recovery_worker())

    try:
        yield

    finally:
        recovery_task.cancel()

        try:
            await recovery_task
        except asyncio.CancelledError:
            logging.info("Recovery worker stopped")


app = FastAPI(title="DispatchCore", lifespan=lifespan)

app.include_router(notification_router)

@app.get("/health")
async def health_check():
    return {"status": "healthy"}