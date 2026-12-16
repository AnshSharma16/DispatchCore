import os
from email.message import EmailMessage

import aiosmtplib
from dotenv import load_dotenv

load_dotenv()


class EmailAdapter:

    async def send(
        self,
        recipient: str,
        subject: str,
        message: str
    ) -> None:

        email = EmailMessage()
        email["From"] = os.getenv("SMTP_SENDER")
        email["To"] = recipient
        email["Subject"] = subject
        email.set_content(message)

        await aiosmtplib.send(
            email,
            hostname=os.getenv("SMTP_HOST"),
            port=int(os.getenv("SMTP_PORT", "587")),
            username=os.getenv("SMTP_USERNAME"),
            password=os.getenv("SMTP_PASSWORD"),
            start_tls=True
        )