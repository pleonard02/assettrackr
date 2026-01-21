from __future__ import annotations

import os
from typing import Optional
from datetime import datetime

from .emailer import send_email_alert


def send_email_safe(*, subject: str, body: str, to_email: Optional[str]) -> bool:
    if not to_email:
        print("⚠️ No email on file. Falling back to console output:\n")
        print(body)
        return False

    try:
        send_email_alert(subject=subject, body=body, to_email=to_email)
        print(f"📧 Email sent to {to_email}")
        return True
    except Exception as e:
        print(f"⚠️ Email failed to send to {to_email}: {e}")
        print("\n--- Fallback Console Message ---")
        print(body)
        return False


def send_sms_stub(*, to_phone: Optional[str], message: str) -> bool:
    """
    SMS stub (no real provider). Prints what would be sent.
    Later you can replace it with Twilio/MessageBird/etc.
    """
    if not to_phone:
        print("⚠️ No phone number on file for SMS stub.")
        print("\n--- SMS Stub (Not Sent) ---")
        print(message)
        return False

    print("\n📱 --- SMS Stub ---")
    print(f"To: {to_phone}")
    print(message)
    print("--- END SMS Stub ---\n")
    return True


def get_manager_sms_target() -> Optional[str]:
    return os.getenv("ASSETTRACKR_MANAGER_PHONE")


def build_ticket_assigned_email(
    *,
    tech_name: str,
    ticket_id: int,
    priority: str,
    title: str,
    asset_tag: Optional[str],
) -> tuple[str, str]:
    subject = f"New Ticket Assigned (#{ticket_id})"
    body = (
        f"Hi {tech_name},\n\n"
        "A new ticket has been assigned to you:\n"
        f"- Ticket ID: {ticket_id}\n"
        f"- Priority: {priority}\n"
        f"- Title: {title}\n"
        f"- Asset: {asset_tag or 'N/A'}\n\n"
        "Please update the ticket status when you begin work.\n\n"
        "- AssetTrackr\n"
    )
    return subject, body


def build_asset_status_email(
    *,
    assigned_to: str,
    asset_tag: str,
    asset_name: str,
    location: Optional[str],
    status_line: str,
) -> tuple[str, str]:
    subject = f"Asset Update: {asset_tag} ({asset_name})"
    body = (
        f"Hi {assigned_to},\n\n"
        f"{status_line}\n\n"
        f"Device: {asset_tag} - {asset_name}\n"
        f"Location: {location or 'IT Department'}\n\n"
        "- IT Support (AssetTrackr)\n"
    )
    return subject, body


def build_offboarding_sms(
    *,
    employee_name: str,
    employee_id: str,
    ticket_id: int,
    asset_lines: str,
) -> str:
    return (
        "🚨 PRIORITY: CRITICAL 🚨\n"
        f"Employee terminated: {employee_name} ({employee_id})\n"
        f"Time: {datetime.now().isoformat(timespec='minutes')}\n"
        f"Ticket: #{ticket_id} (AssetTrackr)\n"
        "Assets to recover NOW:\n"
        f"{asset_lines}\n"
    )