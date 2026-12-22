from fastapi import APIRouter, Depends, HTTPException, Query,  BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from app.tasks.notification_tasks import deliver_notification_task
from app.database import get_db
from app.repositories.notification_repository import NotificationRepository
from app.adapters.email_adapter import EmailAdapter
from app.services.notification_service import NotificationService
from app.schemas import NotificationCreate, NotificationResponse

router = APIRouter(prefix="/notifications", tags=["Notifications"])


def get_notification_service(
    db: AsyncSession = Depends(get_db)
):
    repository = NotificationRepository(db)
    email_adapter = EmailAdapter()

    return NotificationService(repository, email_adapter)


@router.post("/", response_model=NotificationResponse, status_code=201)
async def create_notification(
    data: NotificationCreate,
    background_tasks: BackgroundTasks,
    service: NotificationService = Depends(get_notification_service)
):
    notification=await service.create_notification(
        recipient=data.recipient,
        subject=data.subject,
        message=data.message
    )

    background_tasks.add_task(
        deliver_notification_task,
        notification.id
    )

    return notification


@router.get("/{notification_id}", response_model=NotificationResponse)
async def get_notification(
    notification_id: int,
    service: NotificationService = Depends(get_notification_service)
):
    notification = await service.get_notification(notification_id)

    if notification is None:
        raise HTTPException(status_code=404, detail="Notification not found")

    return notification


@router.get("/", response_model=list[NotificationResponse])
async def get_notifications(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    service: NotificationService = Depends(get_notification_service)
):
    return await service.get_notifications(skip, limit)