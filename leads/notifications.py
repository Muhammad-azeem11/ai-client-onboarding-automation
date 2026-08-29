"""
Notification services for the Lead Management System.

Includes:
    1. `WhatsAppNotifier` - Real Meta API or mock fallback for WhatsApp alerts.
    2. `send_lead_email_notification` - Sends formatted HTML and plain text email
       notifications to the portfolio owner (muhammadazeemzahid1@gmail.com).
"""

import json
import logging
import os
import urllib.error
import urllib.request
from typing import Optional

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags

logger = logging.getLogger(__name__)


# ── EMAIL NOTIFICATION SERVICE ───────────────────────────────────────────────

def send_lead_email_notification(lead, task=None) -> bool:
    """
    Sends an automated email notification when a new client lead is submitted.

    Recipient: settings.LEADS_NOTIFICATION_EMAIL (defaults to muhammadazeemzahid1@gmail.com)
    Sends both HTML and plain-text alternatives via Django's core email framework.

    Args:
        lead: Lead model instance.
        task: Optional linked initial Task model instance.

    Returns:
        True if email was queued/sent successfully, False otherwise.
    """
    recipient = getattr(settings, 'LEADS_NOTIFICATION_EMAIL', 'muhammadazeemzahid1@gmail.com')
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@muhammadazeem.com')

    subject = f"🔔 New Client Inquiry: {lead.name} ({lead.get_service_type_display()})"

    phone_display = lead.phone if lead.phone else 'Not provided'
    budget_display = lead.get_budget_range_display() if lead.budget_range else 'Flexible / Undisclosed'
    company_display = lead.company if lead.company else 'Not provided'
    deadline_display = lead.deadline.strftime('%B %d, %Y') if lead.deadline else 'Not specified'
    task_info = f"\nInitial Action Task Created: [{task.title}] (Due: {task.due_date})" if task else ""

    text_content = (
        f"NEW CLIENT INQUIRY RECEIVED\n"
        f"{'=' * 40}\n\n"
        f"Client Name: {lead.name}\n"
        f"Email: {lead.email}\n"
        f"Phone/WhatsApp: {phone_display}\n"
        f"Company: {company_display}\n"
        f"Service Requested: {lead.get_service_type_display()}\n"
        f"Budget Range: {budget_display}\n"
        f"Target Deadline: {deadline_display}\n"
        f"Source: {lead.get_source_display()}\n"
        f"Submitted At: {lead.created_at.strftime('%B %d, %Y at %I:%M %p')}\n\n"
        f"Project Description / Message:\n"
        f"----------------------------------------\n"
        f"{lead.message}\n"
        f"----------------------------------------\n"
        f"{task_info}\n\n"
        f"View and manage this lead in Django Admin:\n"
        f"http://127.0.0.1:8000/admin/leads/lead/{lead.pk}/change/\n"
    )

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #0f172a; color: #e2e8f0; margin: 0; padding: 20px; }}
            .container {{ max-width: 600px; margin: 0 auto; background-color: #1e293b; border: 1px solid #334155; border-radius: 16px; padding: 30px; box-shadow: 0 10px 25px rgba(0,0,0,0.5); }}
            .header {{ border-bottom: 2px solid #0ea5e9; padding-bottom: 15px; margin-bottom: 25px; }}
            .title {{ font-size: 22px; font-weight: bold; color: #38bdf8; margin: 0; }}
            .badge {{ display: inline-block; background-color: #0ea5e9; color: white; padding: 4px 10px; border-radius: 6px; font-size: 12px; font-weight: bold; font-family: monospace; text-transform: uppercase; }}
            .field-group {{ margin-bottom: 15px; }}
            .label {{ font-size: 11px; text-transform: uppercase; color: #94a3b8; font-weight: bold; font-family: monospace; margin-bottom: 4px; }}
            .value {{ font-size: 15px; color: #f8fafc; font-weight: 500; }}
            .message-box {{ background-color: #0f172a; border-left: 4px solid #38bdf8; padding: 15px; border-radius: 8px; margin-top: 15px; font-size: 14px; line-height: 1.6; color: #cbd5e1; white-space: pre-wrap; }}
            .task-box {{ background-color: rgba(56, 189, 248, 0.1); border: 1px solid rgba(56, 189, 248, 0.3); padding: 12px 16px; border-radius: 8px; margin-top: 20px; color: #38bdf8; font-size: 13px; }}
            .btn {{ display: inline-block; background: linear-gradient(135deg, #0ea5e9, #6366f1); color: white; text-decoration: none; padding: 10px 22px; border-radius: 8px; font-weight: bold; font-size: 14px; margin-top: 25px; text-align: center; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <span class="badge">{lead.get_source_display()}</span>
                <h1 class="title" style="margin-top: 10px;">🔔 New Client Lead Received</h1>
            </div>
            
            <div class="field-group">
                <div class="label">Client Name</div>
                <div class="value">{lead.name}</div>
            </div>
            
            <div class="field-group">
                <div class="label">Email Address</div>
                <div class="value"><a href="mailto:{lead.email}" style="color: #38bdf8;">{lead.email}</a></div>
            </div>
            
            <div class="field-group">
                <div class="label">Phone / WhatsApp</div>
                <div class="value">{phone_display}</div>
            </div>
            
            <div class="field-group">
                <div class="label">Company</div>
                <div class="value">{company_display}</div>
            </div>
            
            <div class="field-group">
                <div class="label">Service Requested</div>
                <div class="value" style="color: #34d399;">{lead.get_service_type_display()}</div>
            </div>
            
            <div class="field-group">
                <div class="label">Budget Range</div>
                <div class="value">{budget_display}</div>
            </div>
            
            <div class="field-group">
                <div class="label">Target Deadline</div>
                <div class="value">{deadline_display}</div>
            </div>
            
            <div class="field-group">
                <div class="label">Project Description</div>
                <div class="message-box">{lead.message}</div>
            </div>
            
            {f'<div class="task-box"><strong>📌 Action Task Generated:</strong> {task.title} (Due: {task.due_date})</div>' if task else ''}
            
            <div style="text-align: center;">
                <a href="http://127.0.0.1:8000/admin/leads/lead/{lead.pk}/change/" class="btn">Open Lead in Admin Panel</a>
            </div>
        </div>
    </body>
    </html>
    """

    try:
        msg = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=from_email,
            to=[recipient],
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send(fail_silently=False)
        logger.info('Notification email sent successfully to %s for lead #%s (%s).', recipient, lead.pk, lead.name)
        return True
    except Exception as exc:
        logger.warning('Email notification failed for lead #%s: %s', lead.pk, exc)
        return False


# ── WHATSAPP NOTIFICATION SERVICE ────────────────────────────────────────────

class WhatsAppNotifier:
    """
    Sends WhatsApp notifications when a new lead is created.
    Automatically degrades to mock/log mode when credentials are unavailable.
    """

    # Meta WhatsApp Business Cloud API endpoint
    _API_URL = 'https://graph.facebook.com/v19.0/{phone_id}/messages'

    def __init__(self):
        self.api_token: Optional[str] = os.environ.get('WHATSAPP_API_TOKEN', '').strip()
        self.phone_id: Optional[str] = os.environ.get('WHATSAPP_PHONE_ID', '').strip()
        self.notify_to: Optional[str] = os.environ.get('WHATSAPP_NOTIFY_TO', '').strip()
        self._is_configured: bool = bool(self.api_token and self.phone_id and self.notify_to)

    def notify_new_lead(self, lead) -> bool:
        """Sends a WhatsApp notification about a newly submitted lead."""
        message = self._build_lead_message(lead)
        if self._is_configured:
            return self._send_real(message)
        else:
            return self._send_mock(message, lead)

    def notify_status_change(self, lead, old_status: str) -> bool:
        """Sends a WhatsApp notification when a lead's status changes."""
        message = (
            f"📊 *Lead Status Updated*\n\n"
            f"*Lead:* {lead.name} <{lead.email}>\n"
            f"*Old Status:* {old_status}\n"
            f"*New Status:* {lead.get_status_display()}"
        )
        if self._is_configured:
            return self._send_real(message)
        else:
            return self._send_mock(message, lead)

    @staticmethod
    def _build_lead_message(lead) -> str:
        phone_display = lead.phone if lead.phone else 'Not provided'
        company_display = lead.company if lead.company else 'Not provided'
        budget_display = lead.get_budget_range_display() if lead.budget_range else 'Not specified'
        deadline_display = lead.deadline.strftime('%B %d, %Y') if lead.deadline else 'Not specified'
        return (
            f"🔔 *New Lead Received!*\n\n"
            f"*Name:* {lead.name}\n"
            f"*Email:* {lead.email}\n"
            f"*Phone:* {phone_display}\n"
            f"*Company:* {company_display}\n"
            f"*Service:* {lead.get_service_type_display()}\n"
            f"*Budget:* {budget_display}\n"
            f"*Deadline:* {deadline_display}\n"
            f"*Message:*\n{lead.message[:300]}{'...' if len(lead.message) > 300 else ''}\n\n"
            f"_Source: {lead.get_source_display()}_"
        )

    def _send_real(self, text: str) -> bool:
        url = self._API_URL.format(phone_id=self.phone_id)
        payload = {
            'messaging_product': 'whatsapp',
            'to': self.notify_to,
            'type': 'text',
            'text': {'body': text},
        }
        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.api_token}',
            },
            method='POST',
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as response:
                if response.status == 200:
                    logger.info('WhatsApp notification sent successfully.')
                    return True
                logger.warning('WhatsApp API returned status %s.', response.status)
                return False
        except Exception as exc:
            logger.warning('WhatsApp send failed: %s', exc)
            return False

    @staticmethod
    def _send_mock(text: str, lead) -> bool:
        logger.info(
            '[MOCK WHATSAPP] Notification for lead "%s" (%s):\n%s',
            lead.name, lead.email, text,
        )
        return True


whatsapp_notifier = WhatsAppNotifier()
