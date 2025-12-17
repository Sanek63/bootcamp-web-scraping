import scrapy

from scrapy.http.response.html import HtmlResponse
from merchantpoint.items import MerchantpointItem


class BrandSpider(scrapy.Spider):
    name = "brand"
    allowed_domains = ["merchantpoint.ru"]
    start_urls = ["https://merchantpoint.ru/sitemap/brands.xml"]

    def parse(self, response: HtmlResponse):
        brand_links = response.xpath('//loc/text()').getall()

        for brand_link in brand_links:
            yield response.follow(
                url=brand_link,
                callback=self.parse_brand,
            )

    def parse_brand(self, response: HtmlResponse):
        brand_description = response.xpath("//div[contains(@class, 'description_brand')]/text()").get()

        for merchant_data in response.xpath("//table[contains(@class, 'finance-table')]//tbody//tr"):
            merchant_url = merchant_data.xpath(".//a/@href").get()
            merchant_address = merchant_data.xpath(".//td[3]/text()").get()

            yield response.follow(
                url=merchant_url,
                callback=self.parse_merchant,
                cb_kwargs={
                    'brand_url': response.url,
                    'brand_description': brand_description,
                    'merchant_address': merchant_address
                }
            )

    def parse_merchant(self, response: HtmlResponse, brand_url, brand_description, merchant_address):
        if merchant_address:
            merchant_address = merchant_address.strip()

        yield MerchantpointItem(
            address=merchant_address,
            merchant_name=response.xpath("//h1/text()").get(),
            mcc=response.xpath("//section[@id='description']//p/a[contains(@href, 'mcc')]/text()").get(),
            geo_coordinates=response.xpath("//div//p[contains(., 'Гео')]/text()").get(),
            org_name=response.xpath("//p/a[contains(@href,'brand')]/text()").get(),
            org_description=brand_description.strip(),
            source_url=brand_url,
        )
