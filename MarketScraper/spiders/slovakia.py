import scrapy
from scrapy.http import HtmlResponse
from scrapy.http import FormRequest
from MarketScraper.utils import Slovakia
import datetime
from scrapy.http import JsonResponse
import json, logging


class SlovakiaSpider(scrapy.Spider):
    name = "slovakia"
    allowed_domains = ["niho.sk"]
    start_urls = ["https://niho.sk/publikovane-projekty"]
    IGNORE = ("project", "protocol", "protokol", "projecktový")

    base_url = "https://niho.sk/wp-admin/admin-ajax.php"
    custom_settings = {"LOG_LEVEL": "INFO"}

    def start_requests(self):
        yield scrapy.Request(self.start_urls[0], callback=self.parse)

        yield self.ajax_request(page=1)

    def ajax_request(self, page: int):
        formdata = {
            "action": ["jet_engine_ajax"],
            "handler": ["listing_load_more"],
            "query[post_status][]": ["publish"],
            "query[post_type]": ["projekty"],
            "query[posts_per_page]": ["8"],
            "query[paged]": ["1"],
            "query[ignore_sticky_posts]": ["1"],
            "query[tax_query][0][taxonomy]": ["stav-projektu"],
            "query[tax_query][0][field]": ["slug"],
            "query[tax_query][0][terms][]": ["publikovane-projekty"],
            "query[tax_query][0][operator]": ["IN"],
            "query[suppress_filters]": ["false"],
            "query[jet_smart_filters]": ["jet-engine/default"],
            "query[signature]": [
                "3482d3e1c2e0129b4fb2bb173d65222848a4446f412778eeeadff61407487189"
            ],
            "widget_settings[lisitng_id]": ["58"],
            "widget_settings[posts_num]": ["8"],
            "widget_settings[columns]": ["1"],
            "widget_settings[columns_tablet]": ["1"],
            "widget_settings[columns_mobile]": ["1"],
            "widget_settings[column_min_width]": ["240"],
            "widget_settings[column_min_width_tablet]": ["240"],
            "widget_settings[column_min_width_mobile]": ["240"],
            "widget_settings[inline_columns_css]": ["true"],
            "widget_settings[post_status][]": ["publish"],
            "widget_settings[max_posts_num]": ["6"],
            "widget_settings[not_found_message]": [
                "Vybraným filtrom nezodpovedajú žiadne projekty"
            ],
            "widget_settings[is_masonry]": ["false"],
            "widget_settings[use_load_more]": ["true"],
            "widget_settings[load_more_id]": ["listing_load_more"],
            "widget_settings[load_more_type]": ["click"],
            "widget_settings[slides_to_scroll]": ["1"],
            "widget_settings[arrows]": ["true"],
            "widget_settings[arrow_icon]": ["fa fa-angle-left"],
            "widget_settings[autoplay]": ["true"],
            "widget_settings[pause_on_hover]": ["true"],
            "widget_settings[autoplay_speed]": ["5000"],
            "widget_settings[infinite]": ["true"],
            "widget_settings[effect]": ["slide"],
            "widget_settings[speed]": ["500"],
            "widget_settings[scroll_slider_on][]": ["desktop", "tablet", "mobile"],
            "widget_settings[custom_query]": ["false"],
            "widget_settings[collapse_first_last_gap]": ["false"],
            "widget_settings[list_items_wrapper_tag]": ["div"],
            "widget_settings[list_item_tag]": ["div"],
            "widget_settings[empty_items_wrapper_tag]": ["div"],
            "page_settings[post_id]": ["false"],
            "page_settings[queried_id]": ["751|WP_Post"],
            "page_settings[element_id]": ["951ddfc5-6535-40c2-8992-f3cbd416d89b"],
            "page_settings[page]": [f"{page}"],
            "listing_type": ["false"],
        }

        cache = datetime.datetime.now().microsecond
        return FormRequest(
            url=f"{self.base_url}?nocache={cache}",
            formdata=formdata,
            callback=self.parse_ajax,
            meta={"page": page},
        )

    def parse(self, response: HtmlResponse):
        yield from self.extract_links(response)

    def parse_ajax(self, response: JsonResponse):
        page = response.meta["page"]
        data = json.loads(response.text)["data"]["html"]
        fresponse = response.replace(body=data)
        links = list(self.extract_links(fresponse))
        if links:
            for item in links:
                yield item
            yield self.ajax_request(page + 1)
        else:
            self.logger.info(f"No more results at page {page}, stopping pagination.")

    def extract_links(self, response: HtmlResponse):
        for a in response.css("a[href$='.pdf']"):
            url = a.attrib["href"]
            text_parts = a.css("::text").getall()
            text = " ".join(t.strip() for t in text_parts if t.strip())
            if any(word in text for word in self.IGNORE):
                self.logger.info(f"[IGNORING] {text} {url}")
                continue
            if text.strip():
                metadata = Slovakia.extract(text)
                metadata["file_urls"] = [response.urljoin(url)]
                # self.logger.setLevel(logging.INFO)
                yield metadata
