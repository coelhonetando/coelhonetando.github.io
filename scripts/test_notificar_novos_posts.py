import unittest

from notificar_novos_posts import instant, payload, select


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


if __name__ == '__main__':
    unittest.main()
