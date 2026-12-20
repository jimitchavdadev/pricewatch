import scrapy
from typing import Any
from .analytics import normalize_product_and_price


class PriceFeedSpider(scrapy.Spider):
    """Scrapy spider for parsing commodity price tables from partner feeds."""

    name = "price_feed_spider"

    def parse(self, response):
        for row in response.css("tr.price-row"):
            raw_name = row.css("td.product::text").get(default="").strip()
            raw_price_text = row.css("td.price::text").get(default="0").strip()
            raw_unit = row.css("td.unit::text").get(default="kg").strip()
            region = row.css("td.region::text").get(default="Central").strip()
            try:
                raw_price = float(raw_price_text.replace("$", "").replace(",", ""))
            except ValueError:
                continue
            norm = normalize_product_and_price(raw_name, raw_price, raw_unit)
            yield {
                "raw_product_name": raw_name,
                "raw_unit": raw_unit,
                "region": region,
                **norm,
            }


def parse_feed_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    normalized = []
    for item in items:
        norm = normalize_product_and_price(
            item["raw_product_name"],
            float(item["raw_price"]),
            item.get("raw_unit", "kg"),
        )
        normalized.append(
            {
                "raw_product_name": item["raw_product_name"],
                "raw_unit": item.get("raw_unit", "kg"),
                "region": item.get("region", "North"),
                "source_name": item.get("source_name", "Regional Wholesale Feed"),
                "source_type": item.get("source_type", "wholesale"),
                **norm,
            }
        )
    return normalized
