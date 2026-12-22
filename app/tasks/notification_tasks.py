
from app.database import SessionLocal
from app.repositories.notification_repository import NotificationRepository
from app.adapters.email_adapter import EmailAdapter
from app.services.notification_service import NotificationService


async def deliver_notification_task(notification_id: int):

    async with SessionLocal() as db:

        repository = NotificationRepository(db)
        email_adapter = EmailAdapter()
        
        service = NotificationService(
            repository=repository,
            email_adapter=email_adapter
        )

        try:
            await service.deliver_notification(notification_id)
        except Exception:
            pass
