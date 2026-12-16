"""Envia Web Push apenas para publicações já disponíveis no portal."""
import json
import os
import re
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener, urlopen

SITE = 'https://coelhonetando.com.br'
API = 'https://api.onesignal.com/notifications?c=push'
POST = re.compile(r'https://www\.instagram\.com/(?:p|reel|tv)/([A-Za-z0-9_-]{4,32})/?')
KEY_NAMESPACE = uuid.UUID('9f22029a-e52f-4ebb-b977-61cad6b772dc')
CONFIG = Path(__file__).resolve().parents[1] / 'avisos/config.json'


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


open_api = build_opener(NoRedirect()).open


def instant(value):
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if dt.tzinfo is None:
        raise ValueError('Timestamp sem fuso horário')
    return dt.astimezone(timezone.utc)


def select(feed, cutoff, now):
    found = {}
    for post in feed:
        if not isinstance(post, dict):
            continue
        try:
            match = POST.fullmatch(post['url'])
            when = instant(post['timestamp'])
        except (AttributeError, KeyError, TypeError, ValueError):
            continue
        if not match or not cutoff < when <= now:
            continue
        code = match.group(1)
        caption = post.get('caption') or ''
        clean = next((' '.join(line.split()) for line in caption.splitlines() if line.strip()), '') if isinstance(caption, str) else ''
        body = clean if len(clean) <= 130 else clean[:129].rstrip() + '…'
        found.setdefault(code, (when, code, body or 'Veja a nova publicação no portal.'))
    return sorted(found.values())


def payload(app_id, code, body):
    return {
        'app_id': app_id, 'target_channel': 'push', 'included_segments': ['Subscribed Users'],
        'headings': {'en': 'Coelhonetando', 'pt': 'Coelhonetando'},
        'contents': {'en': body, 'pt': body},
        'isAnyWeb': True,
        'web_url': f'{SITE}/noticias/materia/{code}/',
        'idempotency_key': str(uuid.uuid5(KEY_NAMESPACE, code)),
        'ttl': 21600,
    }


def main():
    if os.getenv('CN_PUSH_START_AT', '') == '':
        print('Envio desativado: defina CN_PUSH_START_AT após o teste.')
        return
    app_id = json.loads(CONFIG.read_text())['appId']
    value = os.getenv('ONESIGNAL_APP_API_KEY', '')
    if not app_id or not value:
        raise SystemExit('Falta configurar o App ID ou o secret ONESIGNAL_APP_API_KEY.')
    uuid.UUID(app_id)
    now = datetime.now(timezone.utc)
    cutoff = max(instant(os.environ['CN_PUSH_START_AT']), now - timedelta(hours=24))
    feed_url = f'{SITE}/noticias/posts.json'
    with urlopen(Request(feed_url, headers={'Cache-Control': 'no-cache'}), timeout=20) as response:
        if response.geturl() != feed_url:
            raise ValueError('Origem inesperada para o feed.')
        feed = json.load(response)
    if not isinstance(feed, list):
        raise ValueError('O feed não é uma lista de publicações.')
    count = 0
    failed = False
    for _, code, body in select(feed, cutoff, now):
        message = payload(app_id, code, body)
        page = message['web_url']
        try:
            with urlopen(Request(page, method='HEAD'), timeout=15) as response:
                if response.status != 200 or response.geturl() != page:
                    failed = True
                    continue
        except (URLError, TimeoutError):
            failed = True
            continue
        req = Request(API, data=json.dumps(message).encode(),
                      headers={'Authorization': 'Key ' + value, 'Content-Type': 'application/json'},
                      method='POST')
        try:
            with open_api(req, timeout=20) as response:
                result = json.load(response)
        except HTTPError as exc:
            raise SystemExit(f'OneSignal recusou o envio: HTTP {exc.code}.') from None
        if result.get('errors') and not result.get('id'):
            # OneSignal pode responder sem ID quando ainda não há inscritos.
            print('Nenhum envio aceito; confira o público no painel do OneSignal.')
            continue
        count += int(bool(result.get('id')))
    print(f'{count} solicitação(ões) aceita(s) ou já registrada(s) no OneSignal.')
    if failed:
        print('Alguma publicação ainda não respondeu no site e será reavaliada.')
        sys.exit(1)


if __name__ == '__main__':
    try:
        main()
    except (URLError, ValueError, TimeoutError) as exc:
        raise SystemExit(f'Checagem não concluída: {type(exc).__name__}.') from None
