"""Optional integrations used by the SEFEL prototype."""

import hmac
import json
import logging
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from django.conf import settings
from django.urls import reverse
from django.utils import timezone

logger = logging.getLogger(__name__)


def _mask_recipient(channel, recipient):
    """Return a display-safe recipient label for the communications log."""
    value = (recipient or '').strip()
    if not value:
        return 'SEFEL (destinatario por configurar)'
    if channel == 'email' and '@' in value:
        local, domain = value.split('@', 1)
        return f'{local[:1]}***@{domain}'
    digits = ''.join(character for character in value if character.isdigit())
    return f'***{digits[-4:]}' if digits else 'Destinatario protegido'


def normalize_whatsapp_recipient(value):
    """Return a WhatsApp API recipient in digits-only international format."""
    raw = (value or '').strip()
    digits = ''.join(character for character in raw if character.isdigit())
    if raw and not raw.startswith('+') and not digits.startswith('56') and len(digits) in (8, 9):
        digits = '56' + digits
    return digits if 8 <= len(digits) <= 15 else ''


def _demo_recipient(channel, value):
    if channel == 'whatsapp':
        return normalize_whatsapp_recipient(value)
    return (value or '').strip().casefold()


def dispatch_notifications(request, event, data, notifications):
    """Log and dispatch one or more channel-specific messages through n8n.

    ``notifications`` is a list of message descriptions. n8n delivers them and
    posts the result back to the protected status endpoint. In pull mode the
    delivery payload is retained until the protected receipt is recorded.
    """
    from .models import Notification

    callback_url = request.build_absolute_uri(reverse('n8n_notification_status'))
    allowed = {
        'email': _demo_recipient('email', settings.SEFEL_NOTIFY_EMAIL),
        'whatsapp': _demo_recipient('whatsapp', settings.SEFEL_NOTIFY_WHATSAPP),
    }
    contact_channel = data.get('contact_channel')
    contact_value = (
        data.get('contact_phone', data.get('phone')) if contact_channel == 'whatsapp'
        else data.get('contact_email', data.get('email'))
    )
    allowed_contact = allowed.get(contact_channel)
    is_demo_contact = bool(allowed_contact and _demo_recipient(contact_channel, contact_value) == allowed_contact)
    use_pull = settings.SEFEL_N8N_PULL
    transport_ready = not use_pull or bool(os.getenv('SEFEL_N8N_WEBHOOK_TOKEN', '').strip())
    enabled_ids = []
    payload_notifications = []
    links = {}
    if data.get('request_id'): links['request_id'] = data['request_id']
    if data.get('project_id'): links['project_id'] = data['project_id']
    for details in notifications:
        channel = details['channel']
        recipient = details.get('recipient', '')
        if channel == 'whatsapp':
            recipient = normalize_whatsapp_recipient(recipient)
        enabled = bool(
            transport_ready and is_demo_contact and allowed.get(channel)
            and _demo_recipient(channel, recipient) == allowed[channel]
        )
        entry = Notification(
            event=event,
            channel='WhatsApp' if channel == 'whatsapp' else 'Correo',
            recipient=_mask_recipient(channel, recipient),
            message=details['summary'],
            status='queued' if enabled else 'demo',
            **links,
        )
        if not enabled:
            entry.save()
            continue
        payload = {
            'id': entry.event_id,
            'target': details.get('target', 'client'),
            'channel': channel,
            'recipient': recipient,
            'enabled': enabled,
            'recipient_setting': details.get('recipient_setting', ''),
            'subject': details.get('subject', ''),
            'message': details['message'],
            'template_name': details.get('template_name', ''),
            'template_language': details.get('template_language', 'es'),
            'template_parameters': details.get('template_parameters', []),
            'callback_url': callback_url,
        }
        if use_pull:
            if channel == 'email':
                for key in ('template_name', 'template_language', 'template_parameters'):
                    payload.pop(key)
            entry.delivery_payload = payload
        else:
            payload_notifications.append(payload)
        entry.save()
        enabled_ids.append(entry.pk)

    if not enabled_ids:
        return None
    if use_pull:
        return True

    result = send_n8n_event(event, {**data, 'notifications': payload_notifications})
    if result is not True:
        # A receipt can arrive before the webhook HTTP response is processed.
        state = 'demo' if result is None else 'failed'
        Notification.objects.filter(pk__in=enabled_ids, status='queued').update(status=state)
    return result


def valid_n8n_callback_token(value):
    """Compare the callback bearer token without leaking timing information."""
    expected = os.getenv('SEFEL_N8N_WEBHOOK_TOKEN', '').strip()
    parts = (value or '').strip().split(None, 1)
    if len(parts) != 2 or parts[0].lower() != 'bearer': return False
    return bool(expected and hmac.compare_digest(expected, parts[1].strip()))


def send_n8n_event(event, data):
    """Send an event to n8n when configured; return None when disabled."""
    endpoint = os.getenv("SEFEL_N8N_WEBHOOK_URL", "").strip()
    if not endpoint:
        return None

    token = os.getenv("SEFEL_N8N_WEBHOOK_TOKEN", "").strip()
    parsed = urlparse(endpoint)
    local_http = settings.DEBUG and parsed.hostname in {"localhost", "127.0.0.1"}
    if not parsed.netloc or not token or (parsed.scheme != "https" and not local_http):
        logger.warning("n8n integration is configured without a secure URL or token")
        return False

    body = json.dumps(
        {"event": event, "occurred_at": timezone.now().isoformat(), "data": data},
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    request = Request(
        endpoint,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
            "X-SEFEL-Event": event,
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=4) as response:
            return 200 <= response.status < 300
    except (HTTPError, URLError, TimeoutError, OSError) as error:
        reason = error.code if isinstance(error, HTTPError) else type(error).__name__
        logger.warning("n8n event delivery failed: event=%s reason=%s", event, reason)
        return False
