from unittest.mock import patch

from django.test import TestCase, tag
from django.urls import reverse
from django.utils import translation

from main.domain.general.service.ChangelogService import ChangelogUnavailable


@tag('integration')
class ChangelogRouteTest(TestCase):
    @patch('main.interface.ui.controller.general.generalViews.ChangelogService.get_html')
    def test_public_page_has_content_footer_and_seo(self, get_html):
        get_html.return_value = '<h2>Version 1</h2><p>Feature</p>'
        with translation.override('fr'):
            response = self.client.get(reverse('changelog'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<h2>Version 1</h2>', html=True)
        self.assertContains(response, 'href="/changelog"')
        self.assertContains(response, '<title>Historique des versions | AmbianceBoard</title>')
        self.assertContains(response, '<link rel="canonical" href="http://testserver/changelog"')
        self.assertContains(response, '<meta name="description" content="Retrouvez les nouveautés')
        self.assertContains(response, '"@type": "WebPage"')

    @patch('main.interface.ui.controller.general.generalViews.ChangelogService.get_html')
    def test_unavailable_source_returns_503_and_noindex(self, get_html):
        get_html.side_effect = ChangelogUnavailable()
        with translation.override('en'):
            response = self.client.get(reverse('changelog'), HTTP_ACCEPT_LANGUAGE='en')

        self.assertEqual(response.status_code, 503)
        self.assertContains(response, 'temporarily unavailable', status_code=503)
        self.assertContains(response, 'noindex,follow', status_code=503)
        self.assertContains(response, 'href="/changelog"', status_code=503)

    def test_changelog_is_in_sitemap(self):
        response = self.client.get(reverse('sitemap_xml'))
        self.assertContains(response, '<loc>http://testserver/changelog</loc>')
