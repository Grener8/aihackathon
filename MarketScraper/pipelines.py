from itemadapter import ItemAdapter
from scrapy.pipelines.files import FilesPipeline
from scrapy.http import Request, Response
import re
import mimetypes
from pathlib import Path
from typing import cast
import datetime


class MetaDataFilesPipeline(FilesPipeline):
    def __init__(self, store_uri, download_func=None, settings=None, *, crawler=None):
        self.metadata = {
            "name": "Unknown",
            "date": "DD.MM.YYYY",
            "market": "MarketScraper",
            "other": "other",
        }
        self.m = {
            1: "January",
            2: "February",
            3: "March",
            4: "April",
            5: "May",
            6: "June",
            7: "July",
            8: "August",
            9: "September",
            10: "October",
            11: "November",
            12: "December",
        }

        super().__init__(store_uri, download_func, settings, crawler=crawler)

    def file_path(
        self,
        request: Request,
        response: Response | None = None,
        info=None,
        *,
        item=None,
    ) -> str:

        def s(_: str):
            return re.sub(r"[^\w\-_.]", "_", str(_))

        metadata = {k: s(ItemAdapter(item).get(k, v)) for k, v in self.metadata.items()}
        try:
            dt = datetime.datetime.strptime(metadata["date"].strip(), "%d.%m.%Y")
        except Exception:
            dt = datetime.datetime.today()
        day, month, year = dt.strftime("%d"), dt.strftime("%m"), dt.strftime("%Y")

        name = metadata["name"]
        market = metadata["market"]
        other = metadata["other"]
        media_guid = f"{market}/{year}/{month}_{self.m[int(month)]}/{day}/{name}{f'_{other}' if other else ''}"
        media_ext = Path(request.url).suffix
        if media_ext not in mimetypes.types_map:
            media_ext = ""
            media_type = mimetypes.guess_type(request.url)[0]
            if media_type:
                media_ext = cast(str, mimetypes.guess_extension(media_type))
        return f"full/{media_guid}{media_ext}"
