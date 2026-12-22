import logging
from app.adapters.email_adapter import EmailAdapter
from app.models import Notification
from app.repositories.notification_repository import NotificationRepository

logger = logging.getLogger(__name__)

class NotificationService:
    def __init__(
        self,
        repository: NotificationRepository,
        email_adapter: EmailAdapter
    ):
        self.repository = repository
        self.email_adapter = email_adapter

    async def create_notification(
        self,
        recipient: str,
        subject: str,
        message: str
    ):
        notification = Notification(
            recipient=recipient,
            subject=subject,
            message=message
        )

        return await self.repository.create(notification)

    async def get_notification(self, notification_id: int):
        return await self.repository.get_by_id(notification_id)

    async def get_notifications(self, skip: int, limit: int):
        return await self.repository.get_all(skip, limit)

    async def deliver_notification(self, notification_id: int):

        notification = await self.repository.get_by_id(notification_id)

        if notification is None:
            return None

        try:
            await self.email_adapter.send(
                recipient=notification.recipient,
                subject=notification.subject,
                message=notification.message
            )

        except Exception:
            
            logger.exception(
            "Notification delivery failed. Notification ID: %s",
            notification_id
            )
            await self.repository.update_status(notification_id, "failed")
            raise

        return await self.repository.update_status(notification_id, "sent")
