
from pydantic import BaseModel, EmailStr, ConfigDict

class NotificationCreate(BaseModel):
    recipient: EmailStr
    subject: str
    message: str

class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    recipient: str
    subject: str
    message: str
    status: str 