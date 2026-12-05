"""Outgoing email over SMTP. If SMTP is not configured the message is logged and False is returned."""
import logging
import os
import smtplib
from email.message import EmailMessage

log = logging.getLogger("inua.mail")


def send_mail(to, subject, body):
    host = os.getenv("SMTP_HOST")
    if not host:
        log.warning("SMTP_HOST not set; email to %s was not sent", to)
        return False
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = os.getenv("MAIL_FROM", "no-reply@inua.example"), to, subject
    msg.set_content(body)
    try:
        with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "587")), timeout=15) as s:
            s.starttls()
            if os.getenv("SMTP_USER"):
                s.login(os.getenv("SMTP_USER"), os.getenv("SMTP_PASS", ""))
            s.send_message(msg)
        return True
    except Exception:
        log.exception("sending email failed")
        return False
