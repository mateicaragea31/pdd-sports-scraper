from pdd_proiect.spiders.base_spider import BaseNewsSpider


class ExampleSportsSpider(BaseNewsSpider):
    """
    Spider exemplu — înlocuiește selectorii cu cei reali ai site-ului țintă.
    Copiază acest fișier pentru fiecare site nou și ajustează doar câmpurile
    de mai jos; logica de scraping rămâne în BaseNewsSpider.
    """

    name = "example_sports"
    start_urls = ["https://example-sports-site.ro/stiri"]

    # ------------------------------------------------------------------ #
    # Locatori pagina de LISTĂ                                            #
    # ------------------------------------------------------------------ #

    article_link_selector = "h2.article-title a"
    next_page_selector    = "a.pagination-next::attr(href)"

    # ------------------------------------------------------------------ #
    # Locatori pagina de ARTICOL                                         #
    # ------------------------------------------------------------------ #

    title_selector    = "h1.article-title::text"
    summary_selector  = "p.article-lead::text"
    content_selector  = "div.article-body p"
    author_selector   = "span.author-name::text"
    date_selector     = "time.publish-date::attr(datetime)"
    category_selector = "a.article-category::text"
    tags_selector     = "ul.tags li a::text"
    image_selector    = "figure.hero-image img::attr(src)"

    # Format pentru parse_date(); lasă None dacă data e deja ISO-8601
    date_format = None  # ex: "%d.%m.%Y %H:%M"
