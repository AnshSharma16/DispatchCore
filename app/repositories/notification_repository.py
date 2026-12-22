from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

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
        await self.db.commit()
        await self.db.refresh(notification)
        return notification