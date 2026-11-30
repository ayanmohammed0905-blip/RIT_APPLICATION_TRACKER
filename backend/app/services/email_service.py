"""Async SMTP email notification service targeting Mailpit in development."""

import logging
from datetime import datetime
from email.message import EmailMessage

import aiosmtplib

from app.core.config import get_settings

logger = logging.getLogger(__name__)


async def send_email(
    to_email: str,
    subject: str,
    text_body: str,
    html_body: str | None = None,
) -> bool:
    """Send a multipart plain-text/HTML email asynchronously via aiosmtplib."""
    try:
        settings = get_settings()
        if not settings.SMTP_HOST or not settings.SMTP_HOST.strip():
            logger.warning("SMTP_HOST is not configured; skipping email to %s", to_email)
            return False

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = f"{settings.SMTP_FROM_NAME} <{settings.SMTP_FROM}>"
        msg["To"] = to_email
        msg.set_content(text_body)
        if html_body:
            msg.add_alternative(html_body, subtype="html")

        kwargs: dict[str, object] = {
            "hostname": settings.SMTP_HOST,
            "port": settings.SMTP_PORT,
            "start_tls": settings.SMTP_USE_TLS,
            "timeout": 10,
        }
        if settings.SMTP_USERNAME and settings.SMTP_PASSWORD:
            kwargs["username"] = settings.SMTP_USERNAME
            kwargs["password"] = settings.SMTP_PASSWORD

        await aiosmtplib.send(msg, **kwargs)  # type: ignore[arg-type]
        return True
    except Exception as exc:  # noqa: BLE001
        logger.warning("Failed to send email to %s: %s", to_email, exc)
        return False


async def send_application_submitted_email(
    *,
    to_email: str,
    citizen_name: str,
    reference_number: str,
    department_name: str,
    due_date: datetime,
) -> None:
    """Notify citizen that their RTI application was submitted with its statutory due date."""
    due_str = due_date.strftime("%Y-%m-%d %H:%M UTC")
    subject = f"[{reference_number}] RTI Application Submitted"
    text_body = (
        f"Dear {citizen_name},\n\n"
        f"Your RTI application ({reference_number}) has been submitted to {department_name}.\n"
        f"Statutory Due Date: {due_str}\n\n"
        f"Regards,\nRTI Application Tracker"
    )
    html_body = (
        f"<p>Dear {citizen_name},</p>"
        f"<p>Your RTI application <strong>{reference_number}</strong> has been submitted to "
        f"<strong>{department_name}</strong>.</p>"
        f"<p><strong>Statutory Due Date:</strong> {due_str}</p>"
        f"<p>Regards,<br/>RTI Application Tracker</p>"
    )
    await send_email(to_email, subject, text_body, html_body)


async def send_officer_assigned_email(
    *,
    to_email: str,
    citizen_name: str,
    reference_number: str,
    officer_name: str,
) -> None:
    """Notify citizen that a Public Information Officer has been assigned."""
    subject = f"[{reference_number}] Officer Assigned to Your RTI Application"
    text_body = (
        f"Dear {citizen_name},\n\n"
        f"Your RTI application ({reference_number}) has been assigned to PIO {officer_name}.\n\n"
        f"Regards,\nRTI Application Tracker"
    )
    html_body = (
        f"<p>Dear {citizen_name},</p>"
        f"<p>Your RTI application <strong>{reference_number}</strong> has been assigned to "
        f"<strong>{officer_name}</strong>.</p>"
        f"<p>Regards,<br/>RTI Application Tracker</p>"
    )
    await send_email(to_email, subject, text_body, html_body)


async def send_status_updated_email(
    *,
    to_email: str,
    citizen_name: str,
    reference_number: str,
    new_status: str,
    remarks: str,
) -> None:
    """Notify citizen when an officer or admin updates application status or adds remarks."""
    subject = f"[{reference_number}] RTI Status Updated: {new_status}"
    text_body = (
        f"Dear {citizen_name},\n\n"
        f"Your RTI application ({reference_number}) status is now: {new_status}.\n"
        f"Remarks / Response: {remarks}\n\n"
        f"Regards,\nRTI Application Tracker"
    )
    html_body = (
        f"<p>Dear {citizen_name},</p>"
        f"<p>Your RTI application <strong>{reference_number}</strong> status is now: "
        f"<strong>{new_status}</strong>.</p>"
        f"<p><strong>Remarks / Response:</strong><br/>{remarks}</p>"
        f"<p>Regards,<br/>RTI Application Tracker</p>"
    )
    await send_email(to_email, subject, text_body, html_body)
