from unittest.mock import MagicMock, patch

import requests
from django.test import SimpleTestCase, tag

from main.domain.general.service.ChangelogService import (
    CHANGELOG_CACHE_KEY,
    CHANGELOG_URL,
    MAX_CHANGELOG_BYTES,
    ChangelogService,
    ChangelogUnavailable,
)


@tag('unitaire')
class ChangelogServiceTest(SimpleTestCase):
    def setUp(self):
        self.cache_patcher = patch(
            'main.domain.general.service.ChangelogService.CacheFactory.get_default_cache'
        )
        self.cache = self.cache_patcher.start().return_value
        self.addCleanup(self.cache_patcher.stop)
        self.cache.get.return_value = None

    @patch('main.domain.general.service.ChangelogService.requests.get')
    def test_converts_sanitizes_and_caches_markdown(self, get):
        response = get.return_value.__enter__.return_value
        response.status_code = 200
        response.iter_content.return_value = [
            b'## Version 1\n\nFeatures\n- **Feature**\n\n'
            b'```\nExample\n- not a list\n```\n\n'
            b'<script>alert(1)</script>\n\n[bad](javascript:alert(1))'
        ]

        html = ChangelogService().get_html()

        self.assertIn('<h2>Version 1</h2>', html)
        self.assertIn('<li><strong>Feature</strong></li>', html)
        self.assertIn('<code>Example\n- not a list\n</code>', html)
        self.assertNotIn('<script', html)
        self.assertNotIn('href="javascript:', html)
        get.assert_called_once_with(CHANGELOG_URL, timeout=(3, 5), stream=True, allow_redirects=False)
        self.cache.set.assert_called_once_with(CHANGELOG_CACHE_KEY, html, timeout=3600)

    @patch('main.domain.general.service.ChangelogService.requests.get')
    def test_uses_cached_html_without_request(self, get):
        self.cache.get.return_value = '<p>Cached</p>'
        self.assertEqual(ChangelogService().get_html(), '<p>Cached</p>')
        get.assert_not_called()

    @patch('main.domain.general.service.ChangelogService.requests.get')
    def test_unavailable_or_invalid_response_is_not_cached(self, get):
        for value in (requests.Timeout(), b'\xff', b'x' * (MAX_CHANGELOG_BYTES + 1), 302):
            with self.subTest(value=type(value).__name__):
                get.reset_mock()
                response = MagicMock()
                response.status_code = value if isinstance(value, int) else 200
                response.iter_content.return_value = [value] if isinstance(value, bytes) else []
                get.return_value.__enter__.return_value = response
                get.side_effect = value if isinstance(value, Exception) else None
                with self.assertRaises(ChangelogUnavailable):
                    ChangelogService().get_html()
                self.cache.set.assert_not_called()
