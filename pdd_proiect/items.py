import scrapy


class NewsArticleItem(scrapy.Item):
    url         = scrapy.Field()
    source      = scrapy.Field()  # numele site-ului (spider name)
    title       = scrapy.Field()
    summary     = scrapy.Field()  # lead / excerpt
    content     = scrapy.Field()  # corpul articolului
    author      = scrapy.Field()
    published_at = scrapy.Field()  # string ISO-8601 sau None
    scraped_at  = scrapy.Field()  # timestamp scraping
    category    = scrapy.Field()  # fotbal, tenis, etc.
    tags        = scrapy.Field()  # list[str]
    image_url   = scrapy.Field()
