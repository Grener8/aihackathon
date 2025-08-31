import scrapy
from scrapy.spiders import Rule, CrawlSpider
from scrapy.linkextractors import LinkExtractor


class HungarySpider(scrapy.Spider):
    name = "hungary"
    allowed_domains = ["ogyei.gov.hu"]
    start_urls = ["https://ogyei.gov.hu/gyogyszeradatbazis"]
    rules = (
        Rule(LinkExtractor(allow=(r"page=\d+", r"/page/\d+")), follow=True),
        Rule(LinkExtractor(allow=(r"\.pdf$")), callback="parse_pdf"),
    )

    def parse(self, response):
        u = response.url
        print(u)
        yield {
            "pdf_urls":[u]
        }