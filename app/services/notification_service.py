import asyncio
import logging
from app.adapters.email_adapter import EmailAdapter
from app.models import Notification
from app.repositories.notification_repository import NotificationRepository

logger = logging.getLogger(__name__)

class NotificationService:

    MAX_ATTEMPTS = 5
    BASE_DELAY = 1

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

        notification = await self.repository.claim_notification(notification_id)

        if notification is None:
            logger.warning(
                "Notification %s could not be claimed",
                notification_id
            )
            return None

        if notification.attempts >= self.MAX_ATTEMPTS:
            return await self.repository.update_status(
                notification_id,
                "failed"
            )

        while notification.attempts < self.MAX_ATTEMPTS:

            notification = await self.repository.increment_attempts(notification_id)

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
                    "Delivery attempt %s failed for notification %s",
                    notification.attempts,
                    notification_id
                )

                if notification.attempts == self.MAX_ATTEMPTS:
                    return await self.repository.update_status(
                        notification_id, "failed"
                    )

                delay = self.BASE_DELAY * (2 ** (notification.attempts - 1))
                await asyncio.sleep(delay)

            else:
                return await self.repository.update_status(
                    notification_id, "sent"
                )

        return notification
