"""Optional integrations used by the SEFEL prototype."""

import json
import logging
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)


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
