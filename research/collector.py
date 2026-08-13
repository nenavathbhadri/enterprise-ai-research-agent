from dataclasses import dataclass
from typing import Optional

import httpx
import trafilatura


@dataclass
class CollectedDocument:
    title: str
    url: str
    content: str
    publisher: Optional[str] = None


class WebContentCollector:
    """Downloads webpages and extracts their main textual content."""

    def __init__(self, timeout: float = 15.0):
        self.timeout = timeout

    def collect(
        self,
        url: str,
        title: str = "",
    ) -> Optional[CollectedDocument]:

        headers = {
            "User-Agent": (
                "Mozilla/5.0 "
                "(Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 "
                "(KHTML, like Gecko) "
                "Chrome/131.0 Safari/537.36"
            )
        }

        response = httpx.get(
            url,
            headers=headers,
            timeout=self.timeout,
            follow_redirects=True,
        )

        response.raise_for_status()

        content = trafilatura.extract(
            response.text,
            include_comments=False,
            include_tables=True,
            include_links=False,
        )

        if not content:
            raise ValueError("Content extraction returned no usable text.")

        return CollectedDocument(
            title=title,
            url=str(response.url),
            content=content,
        )