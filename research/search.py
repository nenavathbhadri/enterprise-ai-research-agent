from dataclasses import dataclass
from typing import List

from ddgs import DDGS


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str


class SearchProvider:
    """Provider-independent interface for web search."""

    def search(self, query: str, max_results: int = 5) -> List[SearchResult]:
        raise NotImplementedError


class DuckDuckGoSearchProvider(SearchProvider):
    """Web search implementation using DDGS."""

    def search(self, query: str, max_results: int = 5) -> List[SearchResult]:
        results = []

        with DDGS() as ddgs:
            search_results = ddgs.text(
                query,
                max_results=max_results,
            )

            for item in search_results:
                results.append(
                    SearchResult(
                        title=item.get("title", ""),
                        url=item.get("href", ""),
                        snippet=item.get("body", ""),
                    )
                )

        return results