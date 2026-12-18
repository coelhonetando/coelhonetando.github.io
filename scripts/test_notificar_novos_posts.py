import io
import json
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from notificar_novos_posts import SITE, check_article, instant, main, pages_to_notify, payload, select


class NewPostsTest(unittest.TestCase):
    def test_excludes_old_future_and_external_and_deduplicates_post(self):
        when = '2026-12-16T12:00:00+0000'
        def post(url, time=when, caption='Título \n\n resto'):
            return {'url': url, 'timestamp': time, 'caption': caption}
        original = post('https://www.instagram.com/p/novo1/')
        feed = [original, original, post('https://www.instagram.com/reel/novo2/'),
                post('https://www.instagram.com/p/antigo/', '2026-12-16T11:00:00Z'),
                post('https://www.instagram.com/p/futuro/', '2026-12-16T14:00:00Z'),
                post('https://outro.site/p/fora/'), post('https://www.instagram.com/p/invalido/', 'sem data'), {}]
        result = select(feed, instant('2026-12-16T11:00:00Z'), instant('2026-12-16T13:00:00Z'))
        self.assertEqual([(code, body) for _, code, body in result], [('novo1', 'Título'), ('novo2', 'Título')])

    def test_retry_uses_same_key_even_if_caption_changes(self):
        first = payload('app-id', 'novo1', 'A')
        self.assertEqual(first['idempotency_key'], payload('app-id', 'novo1', 'B')['idempotency_key'])
        self.assertNotEqual(first['idempotency_key'], payload('app-id', 'novo2', 'A')['idempotency_key'])
        self.assertEqual(first['web_url'], 'https://coelhonetando.com.br/noticias/materia/novo1/')

    @patch('notificar_novos_posts.time.sleep')
    @patch('notificar_novos_posts.check_article')
    def test_page_that_appears_after_feed_is_rechecked_without_repeating_ready_post(self, check, sleep):
        pending = ('ts', 'novo1', 'Título')
        ready = ('ts', 'novo2', 'Outra')
        check.side_effect = ['HTTP 404', 'ok', 'ok']
        self.assertEqual(list(pages_to_notify([pending, ready])), [(ready, None), (pending, None)])
        self.assertEqual([c.args[0].split('/')[-2] for c in check.call_args_list], ['novo1', 'novo2', 'novo1'])
        sleep.assert_called_once_with(6)

    @patch('notificar_novos_posts.time.sleep')
    @patch('notificar_novos_posts.check_article', return_value='HTTP 404')
    def test_missing_article_remains_deferred(self, check, sleep):
        post = ('ts', 'novo1', 'Título')
        self.assertEqual(list(pages_to_notify([post])), [(post, 'HTTP 404')])
        self.assertEqual(check.call_count, 3)

    @patch('notificar_novos_posts.open_api')
    def test_head_not_supported_falls_back_to_get(self, opener):
        url = SITE + '/noticias/materia/novo1/'
        response = opener.return_value.__enter__.return_value
        response.status = 200
        response.geturl.return_value = url
        opener.side_effect = [HTTPError(url, 405, '', {}, None), opener.return_value]
        self.assertEqual(check_article(url, 5), 'ok')
        self.assertEqual([call.args[0].get_method() for call in opener.call_args_list], ['HEAD', 'GET'])

    @patch('notificar_novos_posts.open_api', side_effect=URLError('temporary failure'))
    def test_network_failure_does_not_mark_page_ready(self, opener):
        self.assertEqual(check_article(SITE + '/noticias/materia/novo1/', 5), 'URLError')

    @patch('notificar_novos_posts.open_api')
    @patch('notificar_novos_posts.check_article')
    @patch('notificar_novos_posts.time.sleep')
    @patch('notificar_novos_posts.CONFIG')
    @patch('notificar_novos_posts.portal_feed', return_value=[])
    @patch('notificar_novos_posts.read_feed')
    def test_main_sends_only_after_retry_confirms_article(self, feed, portal, cfg, sleep, check, api):
        now = datetime.now(timezone.utc)
        cfg.read_text.return_value = '{"appId":"28fdda2a-3e14-4f70-8f31-3b16c6865b3d"}'
        feed.return_value = [
            {'url': f'https://www.instagram.com/p/{code}/', 'timestamp': (now - timedelta(minutes=1)).isoformat(), 'caption': 'Título'}
            for code in ('novo1', 'novo2')
        ]
        check.side_effect = ['HTTP 404', 'ok', 'ok']
        api.return_value.__enter__.side_effect = [
            io.StringIO('{"id":"accepted"}'), io.StringIO('{"id":"accepted"}')
        ]
        env = {'CN_PUSH_START_AT': (now - timedelta(hours=1)).isoformat(), 'ONESIGNAL_APP_API_KEY': 'fake-for-test'}
        with patch.dict('notificar_novos_posts.os.environ', env):
            main()
        self.assertEqual(
            [json.loads(c.args[0].data)['web_url'].split('/')[-2] for c in api.call_args_list],
            ['novo2', 'novo1']
        )


if __name__ == '__main__':
    unittest.main()
