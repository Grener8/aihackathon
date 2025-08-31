import scrapy
from scrapy_playwright.page import PageMethod
from scrapy.http import HtmlResponse


class PortugalSpider(scrapy.Spider):
    name = "portugal"
    allowed_domains = ["www.infarmed.pt"]
    start_urls = [
        "https://www.infarmed.pt/web/infarmed/relatorios-de-avaliacao-de-financiamento-publico"
    ]

    custom_settings = {
        "DOWNLOAD_HANDLERS": {
            "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
            "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
        },
        "TWISTED_REACTOR": "twisted.internet.asyncioreactor.AsyncioSelectorReactor",
        "PLAYWRIGHT_DEFAULT_CONTEXT_PROPERTIES": None,
    }

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(
                url.strip(),
                meta={
                    "playwright": True,
                    "playwright_include_page": True,
                    "playwright_page_methods": [
                        PageMethod(
                            "wait_for_selector", "div.table-responsive", timeout=10000
                        ),
                    ],
                },
                errback=self.errback,
            )

    def parse(self, response: HtmlResponse):
        page = response.meta["playwright_page"]

        if "já não se encontra disponível" in response.text:
            self.logger.warning("Content is no longer available on the page.")
            yield {
                "error": "Content not available",
                "url": response.url,
                "message": "Este conteúdo já não se encontra disponível.",
            }
            return
        table = response.css("div.table-responsive table")
        if not table:
            self.logger.warning("No table found on the page.")
            return
        rows = table.css("tr")
        self.logger.info(f"Found {len(rows)} rows in the table.")
        for row in rows:
            cells = row.css("td")
            if not cells:
                continue
            item = {}
            for cell in cells:
                key = cell.attrib.get("data-title")
                if not key:
                    continue
                key = key.strip()
                link = cell.css("a::attr(href)").get()
                if link:
                    value = response.urljoin(link)
                    item["file_urls"] = [value]
                else:
                    value = "".join(cell.css("::text").getall()).strip()
                    item[key] = value
            yield item
        yield from self.close_page(page)

    def close_page(self, page):
        try:
            yield page.close()
        except Exception as e:
            self.logger.error(f"Error closing page: {e}")

    async def errback(self, failure):
        page = failure.request.meta.get("playwright_page")
        if page:
            await page.close()
        self.logger.error(f"Request failed: {failure}")
