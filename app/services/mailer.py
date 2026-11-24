from email.message import EmailMessage
import os
import smtplib


def send_demo_email(to_email: str, invite_code: str) -> None:
  smtp_host = os.getenv("SMTP_HOST", "smtp.office365.com")
  smtp_port = int(os.getenv("SMTP_PORT", "587"))
  smtp_user = os.getenv("SMTP_USER", "")
  smtp_password = os.getenv("SMTP_PASSWORD", "")

  msg = EmailMessage()
  msg["Subject"] = "Jashaling Demo Invite"
  msg["From"] = smtp_user
  msg["To"] = to_email
  msg.set_content(f"Your demo invite code is: {invite_code}")

  with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
    server.ehlo()
    server.starttls()
    server.ehlo()
    server.login(smtp_user, smtp_password)
    server.send_message(msg)