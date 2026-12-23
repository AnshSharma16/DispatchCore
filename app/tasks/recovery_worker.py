import asyncio
import logging

from app.database import SessionLocal
from app.repositories.notification_repository import NotificationRepository
from app.tasks.notification_tasks import deliver_notification_task

logger = logging.getLogger(__name__)

async def recovery_worker():
    while True:
        try:
            async with SessionLocal() as db:
                repository = NotificationRepository(db)

                recovered_ids = await repository.recover_stale_notifications()

            for notification_id in recovered_ids:
                asyncio.create_task(
                    deliver_notification_task(notification_id)
                )

            if recovered_ids:
                logger.info(
                    "Recovered and scheduled notifications: %s",
                    recovered_ids
                )

        except Exception:
            logger.exception("Periodic notification recovery failed")

        await asyncio.sleep(60)