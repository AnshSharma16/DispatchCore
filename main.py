from fastapi import FastAPI
from app.api.routes.notifications import router as notification_router

app = FastAPI(title="DispatchCore")

app.include_router(notification_router)


@app.get("/health")
async def health_check():
    return {"status": "healthy"}