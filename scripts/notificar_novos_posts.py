"""Envia Web Push apenas para publicações já disponíveis no portal."""
import json
import os
import re
import sys
import time
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener, urlopen

SITE = 'https://coelhonetando.com.br'
API = 'https://api.onesignal.com/notifications?c=push'
POST = re.compile(r'https://www\.instagram\.com/(?:p|reel|tv)/([A-Za-z0-9_-]{4,32})/?')
PORTAL = re.compile(r'portal-[a-z0-9]+(?:-[a-z0-9]+)*')
PORTAL_FEED = 'noticias/publicacoes-do-portal.json'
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


def select(feed, cutoff, now, portal=False):
    found = {}
    for post in feed:
        if not isinstance(post, dict):
            continue
        try:
            raw = post['slug' if portal else 'url']
            match = PORTAL.fullmatch(raw) if portal and isinstance(raw, str) and len(raw) <= 80 else POST.fullmatch(raw) if not portal else None
            when = instant(post['timestamp'])
        except (AttributeError, KeyError, TypeError, ValueError):
            continue
        if not match or not cutoff < when <= now:
            continue
        code = match.group(0) if portal else match.group(1)
        caption = post.get('caption') or ''
        clean = next((' '.join(line.split()) for line in caption.splitlines() if line.strip()), '') if isinstance(caption, str) else ''
        body = clean if len(clean) <= 130 else clean[:129].rstrip() + '…'
        found.setdefault(code, (when, code, body or 'Veja a nova publicação no portal.'))
    return sorted(found.values())


def payload(app_id, code, body):
    return {
        'app_id': app_id, 'target_channel': 'push', 'included_segments': ['Total Users'],
        'headings': {'en': 'Coelhonetando', 'pt': 'Coelhonetando'},
        'contents': {'en': body, 'pt': body},
        'isAnyWeb': True,
        'web_url': f'{SITE}/noticias/materia/{code}/',
        'idempotency_key': str(uuid.uuid5(KEY_NAMESPACE, code)),
        'ttl': 21600,
    }


def read_feed(path):
    feed_url = f'{SITE}/{path}'
    with urlopen(Request(feed_url, headers={'Cache-Control': 'no-cache'}), timeout=20) as response:
        if response.geturl() != feed_url:
            raise ValueError('Origem inesperada para o feed.')
        feed = json.load(response)
    if not isinstance(feed, list):
        raise ValueError('O feed não é uma lista de publicações.')
    return feed


def portal_feed():
    if os.getenv('CN_WAIT_PORTAL') != 'true':
        return read_feed(PORTAL_FEED)
    expected = json.loads((CONFIG.parents[1] / PORTAL_FEED).read_text())
    print('Aguardando o portal disponibilizar o novo conteúdo.', flush=True)
    for _ in range(25):
        try:
            live = read_feed(PORTAL_FEED)
            if all(post in live for post in expected):
                return live
        except (URLError, ValueError, TimeoutError):
            pass
        time.sleep(8)
    raise ValueError('A versão publicada do portal ainda não está disponível.')


def check_article(page, timeout):
    """Do not notify for redirects, missing pages or network failures."""
    def request(method):
        req = Request(page, method=method, headers={'Cache-Control': 'no-cache'})
        with open_api(req, timeout=timeout) as response:
            return 'ok' if response.status == 200 and response.geturl() == page else 'resposta inesperada'
    try:
        try:
            return request('HEAD')
        except HTTPError as exc:
            if exc.code not in (405, 501):
                raise
            return request('GET')
    except HTTPError as exc:
        return f'HTTP {exc.code}'
    except (URLError, TimeoutError) as exc:
        return type(exc).__name__


def pages_to_notify(publications):
    # A feed update can be visible before the corresponding article.
    pending = [(post, '') for post in publications]
    retry_until = None
    for attempt, delay in enumerate((0, 6, 14)):
        if not pending:
            break
        if attempt:
            if retry_until is None:
                retry_until = time.monotonic() + 45
            remaining = retry_until - time.monotonic()
            if remaining <= delay:
                break
            time.sleep(delay)
        still_pending = []
        for post, previous in pending:
            _, code, _ = post
            timeout = 12 if not attempt else min(5, retry_until - time.monotonic())
            if timeout <= 0:
                still_pending.append((post, previous))
                continue
            status = check_article(f'{SITE}/noticias/materia/{code}/', timeout)
            if status == 'ok':
                yield post, None
            else:
                still_pending.append((post, status))
        pending = still_pending
    for post, reason in pending:
        yield post, reason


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
    feed = read_feed('noticias/posts.json')
    portal = portal_feed()
    now = datetime.now(timezone.utc)
    count = 0
    failed = False
    selected = sorted(select(feed, cutoff, now) + select(portal, cutoff, now, portal=True))
    for (_, code, body), deferred in pages_to_notify(selected):
        if deferred:
            print(f'Aviso adiado: {code} ({deferred}).', flush=True)
            failed = True
            continue
        message = payload(app_id, code, body)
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
            raise SystemExit('OneSignal não aceitou pelo menos um dos avisos.')
        count += int(bool(result.get('id')))
    print(f'{len(selected)} publicação(ões) nova(s); {count} aviso(s) aceito(s) ou já registrado(s) no OneSignal.')
    if failed:
        print('Alguma publicação ainda não respondeu no site e será reavaliada.')
        sys.exit(1)


if __name__ == '__main__':
    try:
        main()
    except (URLError, ValueError, TimeoutError) as exc:
        raise SystemExit(f'Checagem não concluída: {type(exc).__name__}.') from None
