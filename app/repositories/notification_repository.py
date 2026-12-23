from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func
from datetime import datetime, timedelta, timezone

from app.models import Notification


class NotificationRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, notification: Notification):
        self.db.add(notification)
        await self.db.commit()
        await self.db.refresh(notification)
        return notification

    async def get_by_id(self, notification_id: int):
        statement = select(Notification).where(
            Notification.id == notification_id
        )

        result = await self.db.execute(statement)
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 10):
        statement = (
            select(Notification)
            .order_by(Notification.id)
            .offset(skip)
            .limit(limit)
        )

        result = await self.db.execute(statement)
        return result.scalars().all()

    async def update_status(
        self,
        notification_id: int,
        status: str
    ):

        notification = await self.get_by_id(notification_id)

        if notification is None:
            return None

        notification.status = status

        if status in ("sent", "failed"):
            notification.processing_started_at = None

        await self.db.commit()
        await self.db.refresh(notification)

        return notification

    async def increment_attempts(self, notification_id: int):
        notification = await self.get_by_id(notification_id)

        if notification is None:
            return None

        notification.attempts += 1

        await self.db.commit()
        await self.db.refresh(notification)

        return notification

    async def claim_notification(self, notification_id: int):
        statement = (
            update(Notification)
            .where(
                Notification.id == notification_id,
                Notification.status == "pending"
            )
            .values(status="processing", processing_started_at=func.now())
            .returning(Notification)
        )

        result = await self.db.execute(statement)
        notification = result.scalar_one_or_none()

        await self.db.commit()

        return notification

    async def recover_stale_notifications(self):
        cutoff_time = datetime.now(timezone.utc) - timedelta(minutes=5)

        statement = (
            update(Notification)
            .where(
                Notification.status == "processing",
                Notification.processing_started_at < cutoff_time
            )
            .values(
                status="pending",
                processing_started_at=None
            )
            .returning(Notification.id)
        )

        result = await self.db.execute(statement)
        recovered_ids = result.scalars().all()

        await self.db.commit()

        return recovered_ids