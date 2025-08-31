from datetime import datetime
from itertools import islice


class Slovakia:
    class exclude:
        strings = ["pdf", "kb", "mb"]
        symbols = ["."]

    @staticmethod
    def is_date(tok: str):
        for fmt in ("%d.%m.%Y", "%d.%m.%y", "%d.%m.%Y.", "%d.%m.%y."):
            try:
                datetime.strptime(tok.strip("."), fmt)
                return True
            except ValueError:
                continue
        return False

    @classmethod
    def strip_symbols(cls, s: str):
        for sym in cls.exclude.symbols:
            s = s.replace(sym, "")
        return s

    @classmethod
    def extract(cls, text: str):
        it = [
            tok
            for tok in text.split()
            if (cls.strip_symbols(tok).isalpha() or cls.is_date(tok))
            and tok.lower() not in cls.exclude.strings
        ]
        date = it[-1]
        name = " ".join(i for i in it).replace(date, "")
        return {"name": name, "date": date, "other": "", "market": "slovakia"}


class Portugal:
    @classmethod
    def sanitize(cls, metadata: dict):
        print(metadata)
        return metadata
