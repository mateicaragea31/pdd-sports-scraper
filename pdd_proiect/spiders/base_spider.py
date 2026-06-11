from __future__ import annotations

import re
from abc import abstractmethod
from datetime import datetime, timezone

import scrapy

from pdd_proiect.items import NewsArticleItem


class BaseNewsSpider(scrapy.Spider):
    """
    Schelet comun pentru toate spider-ele de știri sportive.

    Subclasele trebuie să definească:
      - name, start_urls
      - Selectorii CSS/XPath de mai jos (sau să suprascrie metodele extract_*)

    Fluxul implicit:
      parse()          → urmărește linkurile de articole de pe pagina de listă
      parse_article()  → extrage câmpurile unui articol și returnează NewsArticleItem
    """

    # ------------------------------------------------------------------ #
    # Locatori pagina de LISTĂ                                            #
    # ------------------------------------------------------------------ #

    # Selector pentru linkurile articolelor de pe pagina de index
    article_link_selector: str | None = None

    # Selector pentru butonul / linkul „pagina următoare" (None = fără paginare)
    next_page_selector: str | None = None

    # ------------------------------------------------------------------ #
    # Locatori pagina de ARTICOL                                          #
    # ------------------------------------------------------------------ #

    title_selector:    str | None = None
    summary_selector:  str | None = None
    content_selector:  str | None = None   # poate returna mai multe noduri
    author_selector:   str | None = None
    date_selector:     str | None = None
    category_selector: str | None = None
    tags_selector:     str | None = None   # poate returna mai multe noduri
    image_selector:    str | None = None   # selector pentru src-ul imaginii principale

    # Format strptime folosit în parse_date(); suprascrie în subclasă dacă diferă
    date_format: str | None = None  # ex: "%d.%m.%Y %H:%M"

    # ------------------------------------------------------------------ #
    # Navigare                                                            #
    # ------------------------------------------------------------------ #

    def parse(self, response):
        if not self.article_link_selector:
            self.logger.warning("article_link_selector nedefinit în %s", self.name)
            return

        for link in response.css(self.article_link_selector):
            yield response.follow(link, self.parse_article)

        if self.next_page_selector:
            next_page = response.css(self.next_page_selector).get()
            if next_page:
                yield response.follow(next_page, self.parse)

    # ------------------------------------------------------------------ #
    # Parsare articol                                                     #
    # ------------------------------------------------------------------ #

    def parse_article(self, response):
        item = NewsArticleItem(
            url         = response.url,
            source      = self.name,
            scraped_at  = datetime.now(timezone.utc).isoformat(),
            title       = self.extract_title(response),
            summary     = self.extract_summary(response),
            content     = self.extract_content(response),
            author      = self.extract_author(response),
            published_at= self.extract_date(response),
            category    = self.extract_category(response),
            tags        = self.extract_tags(response),
            image_url   = self.extract_image(response),
        )
        return item

    # ------------------------------------------------------------------ #
    # Metode de extracție — suprascrie pentru logică specială             #
    # ------------------------------------------------------------------ #

    def extract_title(self, response) -> str | None:
        return self._first_text(response, self.title_selector)

    def extract_summary(self, response) -> str | None:
        return self._first_text(response, self.summary_selector)

    def extract_content(self, response) -> str | None:
        if not self.content_selector:
            return None
        parts = response.css(self.content_selector).getall()
        text = " ".join(self._strip_tags(p) for p in parts)
        return re.sub(r"\s{2,}", " ", text).strip() or None

    def extract_author(self, response) -> str | None:
        return self._first_text(response, self.author_selector)

    def extract_date(self, response) -> str | None:
        raw = self._first_text(response, self.date_selector)
        if not raw:
            return None
        if self.date_format:
            try:
                return datetime.strptime(raw.strip(), self.date_format).isoformat()
            except ValueError:
                self.logger.debug("Nu am putut parsa data '%s' cu formatul '%s'", raw, self.date_format)
        return raw.strip()

    def extract_category(self, response) -> str | None:
        return self._first_text(response, self.category_selector)

    def extract_tags(self, response) -> list[str]:
        if not self.tags_selector:
            return []
        return [t.strip() for t in response.css(self.tags_selector).getall() if t.strip()]

    def extract_image(self, response) -> str | None:
        if not self.image_selector:
            return None
        src = response.css(self.image_selector).get()
        if src:
            return response.urljoin(src)
        return None

    # ------------------------------------------------------------------ #
    # Utilitare interne                                                   #
    # ------------------------------------------------------------------ #

    def _first_text(self, response, selector: str | None) -> str | None:
        if not selector:
            return None
        value = response.css(selector).get("")
        return self._strip_tags(value).strip() or None

    @staticmethod
    def _strip_tags(html: str) -> str:
        return re.sub(r"<[^>]+>", " ", html)
