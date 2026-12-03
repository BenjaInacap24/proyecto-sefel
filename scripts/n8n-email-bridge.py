#!/usr/bin/env python3
"""Relay notifications from the public SEFEL pilot to its local n8n workflow."""

import json
import os
import time
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener


QUEUE_URL = 'https://proyecto-sefel.vercel.app/integraciones/n8n/notificaciones/pendientes/'
WEBHOOK_URL = 'http://127.0.0.1:5678/webhook/sefel'
POLL_SECONDS = 30


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, url):
        return None


def main():
    token = os.getenv('SEFEL_N8N_WEBHOOK_TOKEN', '').strip()
    if not token:
        raise SystemExit('Configura el token compartido de SEFEL antes de iniciar el puente.')

    opener = build_opener(ProxyHandler({}), NoRedirect())
    headers = {'Content-Type': 'application/json', 'Authorization': f'Bearer {token}'}
    previous_error = None
    print('Puente de correo de SEFEL iniciado.', flush=True)
    while True:
        delay = POLL_SECONDS
        try:
            with opener.open(Request(QUEUE_URL, data=b'{}', headers=headers), timeout=12) as response:
                batch = response.read()
            if json.loads(batch)['data']['notifications']:
                with opener.open(Request(WEBHOOK_URL, data=batch, headers=headers), timeout=12):
                    print('Aviso entregado al flujo local de n8n.', flush=True)
                delay = 1
        except (OSError, ValueError, KeyError, TypeError) as error:
            detail = f'HTTP {error.code}' if isinstance(error, HTTPError) else type(error).__name__
            if detail != previous_error:
                print(f'El puente volverá a comprobar la conexión ({detail}).', flush=True)
            previous_error = detail
        else:
            if previous_error:
                print('Conexión del puente recuperada.', flush=True)
            previous_error = None
        time.sleep(delay)


if __name__ == '__main__':
    main()
