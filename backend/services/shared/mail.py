import smtplib
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from html import escape

from flask import current_app

from backend.db import transaction
from backend.models.shared import mail


def check_mailpit():
    with smtplib.SMTP(current_app.config["MAILPIT_HOST"], current_app.config["MAILPIT_SMTP_PORT"], timeout=5) as smtp:
        smtp.noop()


def deliver_mail(recipient, subject, body, key):
    if mail.was_delivered(key):
        return False
    message = EmailMessage()
    message["From"] = current_app.config["MAIL_FROM"]
    message["To"] = recipient
    message["Subject"] = subject
    message["Date"] = formatdate(localtime=False)
    message["Message-ID"] = make_msgid(domain="trekly.local")
    message.set_content(f"{subject}. View the HTML message in the Trekly Mailpit inbox.")
    message.add_alternative(f'<html><body style="font-family:Arial,sans-serif;color:#19251f;background:#f5f7f5;padding:24px"><main style="max-width:680px;margin:auto;background:white;padding:28px;border-radius:12px"><p style="color:#153f32;font-weight:bold">Trekly</p>{body}<hr><p style="font-size:12px;color:#6e7b74">{escape(subject)} · Trekking Management</p></main></body></html>', subtype="html")
    with smtplib.SMTP(current_app.config["MAILPIT_HOST"], current_app.config["MAILPIT_SMTP_PORT"], timeout=10) as smtp:
        smtp.send_message(message)
    with transaction():
        mail.record_delivery(key)
    return True
