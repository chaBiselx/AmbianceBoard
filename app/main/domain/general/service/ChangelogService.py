import bleach
import markdown
import requests
from markdown.extensions import Extension
from markdown.preprocessors import Preprocessor

from main.domain.common.utils.cache.CacheFactory import CacheFactory


CHANGELOG_URL = "https://raw.githubusercontent.com/chaBiselx/AmbianceBoard/refs/heads/master/TAGS.md"
CHANGELOG_CACHE_KEY = "public_changelog_html_v2"
MAX_CHANGELOG_BYTES = 1024 * 1024


class ChangelogListPreprocessor(Preprocessor):
    def run(self, lines: list[str]) -> list[str]:
        result = []
        for line in lines:
            if (
                line.startswith("- ")
                and result
                and result[-1]
                and not result[-1][0].isspace()
                and result[-1][0] not in "#>*+-`~"
            ):
                result.append("")
            result.append(line)
        return result


class ChangelogListExtension(Extension):
    def extendMarkdown(self, md: markdown.Markdown) -> None:
        # Run after fenced code and HTML blocks have been extracted.
        md.preprocessors.register(ChangelogListPreprocessor(md), "changelog_lists", 19)


class ChangelogUnavailable(Exception):
    pass


class ChangelogService:
    def get_html(self) -> str:
        cache = CacheFactory.get_default_cache()
        cached_html = cache.get(CHANGELOG_CACHE_KEY)
        if cached_html is not None:
            return cached_html

        try:
            with requests.get(
                CHANGELOG_URL, timeout=(3, 5), stream=True, allow_redirects=False
            ) as response:
                response.raise_for_status()
                if response.status_code != 200:
                    raise requests.RequestException("Unexpected changelog response status")
                content = bytearray()
                for chunk in response.iter_content(chunk_size=8192):
                    content.extend(chunk)
                    if len(content) > MAX_CHANGELOG_BYTES:
                        raise ValueError("Changelog exceeds the maximum size")
                source = content.decode("utf-8")
        except (requests.RequestException, UnicodeDecodeError, ValueError) as exc:
            raise ChangelogUnavailable("Unable to retrieve the changelog") from exc

        html = markdown.markdown(source, extensions=["extra", ChangelogListExtension()])
        cleaned = bleach.clean(
            html,
            tags={
                "p", "br", "strong", "em", "a", "ul", "ol", "li", "h1", "h2",
                "h3", "h4", "h5", "h6", "hr", "blockquote", "pre", "code",
                "table", "thead", "tbody", "tr", "th", "td",
            },
            attributes={"a": ["href", "title"]},
            protocols={"http", "https", "mailto"},
            strip=True,
        )
        cache.set(CHANGELOG_CACHE_KEY, cleaned, timeout=3600)
        return cleaned
