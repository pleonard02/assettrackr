import os
import smtplib
from email.message import EmailMessage

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587


def send_email_alert(subject: str, body: str, to_email: str) -> None:
    user = os.getenv("ASSETTRACKR_EMAIL")
    app_password = os.getenv("ASSETTRACKR_EMAIL_APP_PASSWORD")

    if not user or not app_password:
        raise RuntimeError(
            "Missing email credentials. "
            "Set ASSETTRACKR_EMAIL and ASSETTRACKR_EMAIL_APP_PASSWORD."
        )

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = to_email
    msg.set_content(body)

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as smtp:
        smtp.ehlo()
        smtp.starttls()
        smtp.login(user, app_password)
        smtp.send_message(msg)
