import scrapy
from scrapy_playwright.page import PageMethod


class SwitzerlandSpider(scrapy.Spider):
    name = "switzerland"
    allowed_domains = ["bag.admin.ch"]
    start_urls = [
        "https://www.bag.admin.ch/de/veroeffentlichungen-des-bag-zur-spezialitaetenliste"
    ]

    custom_settings = {
        "DOWNLOAD_HANDLERS": {
            "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
            "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
        },
        "TWISTED_REACTOR": "twisted.internet.asyncioreactor.AsyncioSelectorReactor",
        "PLAYWRIGHT_LAUNCH_OPTIONS": {"headless": True},
        "ROBOTSTXT_OBEY": False,
        "DOWNLOAD_DELAY": 1,
        "DOWNLOAD_TIMEOUT": 30,
        "USER_AGENT": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ),
        "LOG_LEVEL": "INFO",
    }

    async def start(self):
        for url in self.start_urls:
            yield scrapy.Request(
                url,
                meta={
                    "playwright": True,
                    "playwright_include_page": True,  # Important: keep the page object
                    "playwright_page_methods": [
                        # First, click the accordion header to expand it
                        PageMethod("click", "drawer-button-Dokumente-doc-1imkllar614"),
                        # Then wait for the drawer to become visible
                        PageMethod(
                            "wait_for_selector",
                            "accordion__drawer",    
                            state="visible",
                            timeout=60000,
                        ),
                    ],
                },
                callback=self.parse,
            )

    async def parse(self, response):
        page = response.meta["playwright_page"]
        try:
            # Now extract the data
            for item in response.css("div.accordion__drawer a.download-item"):
                pdf_url = item.attrib.get("href")
                if not pdf_url or not pdf_url.lower().endswith(".pdf"):
                    continue

                title = item.css("h4.download-item__title::text").get()
                date_texts = item.css(
                    "p.download-item__meta-info span.meta-info__item::text"
                ).getall()
                date = date_texts[-1].strip() if date_texts else None

                yield {
                    "title": title,
                    "date": date,
                    "file_urls": []#[response.urljoin(pdf_url)],
                }
        finally:
            await page.close()  # Always close the page when done
