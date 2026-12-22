import logging
from fastapi import FastAPI
from app.api.routes.notifications import router as notification_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

app = FastAPI(title="DispatchCore")

app.include_router(notification_router)

@app.get("/health")
async def health_check():
    return {"status": "healthy"}