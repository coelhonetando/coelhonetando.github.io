"""Teste isolado: uma página real, uma inscrição verificada, sem segmentos."""
import json
import os
import re
import time
import uuid
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request

from notificar_novos_posts import API, CONFIG, SITE, open_api, payload

URL = f'{SITE}/avisos/teste-automatico/'
TEST_FILE = Path(__file__).resolve().parents[1] / 'avisos/teste-automatico/index.html'
MATCH = re.search(rb'data-cn-teste="([0-9]{4}-[0-9]{2}-[0-9]{2}-push-([0-9]{1,3}))"', TEST_FILE.read_bytes())
if not MATCH:
    raise SystemExit('Identificador da publicação de teste não encontrado.')
MARKER = MATCH[0]
TEST_SLUG, TEST_NUMBER = (part.decode('ascii') for part in MATCH.groups())


def one_device(test_id, app_id):
    target = str(uuid.UUID(test_id))
    data = payload(str(uuid.UUID(app_id)), 'cn-teste-automatico-' + TEST_SLUG,
                   'Publicação de teste: toque no aviso para conferir se ele abre a página certa.')
    del data['included_segments']
    data['include_subscription_ids'] = [target]
    data['web_url'] = URL
    data['ttl'] = 900
    data['headings'] = {'en': f'🔔 Teste {TEST_NUMBER} do Coelhonetando', 'pt': f'🔔 Teste {TEST_NUMBER} do Coelhonetando'}
    return data


def main():
    key = os.environ.get('ONESIGNAL_APP_API_KEY', '')
    target = os.environ.get('CN_PUSH_TEST_SUBSCRIPTION_ID', '')
    if not key or not target:
        raise SystemExit('Falta o segredo de envio ou o destinatário privado. Nenhum envio.')
    app_id = json.loads(CONFIG.read_text())['appId']
    try:
        data = one_device(target, app_id)
    except (TypeError, ValueError):
        raise SystemExit('Configuração de teste inválida. Nenhum envio.') from None
    print('Aguardando a publicação do teste no domínio oficial.', flush=True)
    for _ in range(30):
        try:
            with open_api(Request(URL, headers={'Cache-Control':'no-cache'}), timeout=8) as response:
                if response.status == 200 and MARKER in response.read(65536):
                    break
        except (URLError, TimeoutError):
            pass
        time.sleep(9)
    else:
        raise SystemExit('A página de teste ainda não apareceu no domínio. Nenhum envio.')
    req = Request(API, data=json.dumps(data).encode(),
                  headers={'Authorization': 'Key '+key, 'Content-Type': 'application/json'}, method='POST')
    try:
        with open_api(req, timeout=20) as response:
            result = json.load(response)
    except HTTPError as exc:
        raise SystemExit(f'OneSignal retornou HTTP {exc.code}.') from None
    except (URLError, ValueError, TimeoutError):
        raise SystemExit('O retorno do OneSignal não foi confirmado.') from None
    if not result.get('id'):
        raise SystemExit('OneSignal não aceitou o teste direcionado.')
    print('OneSignal aceitou o teste automático para a única inscrição configurada.')


if __name__ == '__main__':
    main()
