"""Extract a current snapshot, without storing history or sending mail."""
from urllib.parse import urlsplit
import scrapy

SOURCE = "https://dev.bg/company/jobs/python/?_job_location=sofiya%2Cremote&_seniority=mid-level"

def location_from_badges(badges):
    text = " ".join(badges).casefold()
    if "hybrid" in text or "хибрид" in text:
        return "Hybrid"
    if "remote" in text or "дистанцион" in text:
        return "Remote"
    if "on site" in text or "on-site" in text or "офис" in text:
        return "On-site"
    return "Not specified"

class DevBgSpider(scrapy.Spider):
    name = "devbg"
    allowed_domains = ["dev.bg"]
    start_urls = [SOURCE]
    custom_settings = {
        "ROBOTSTXT_OBEY": True, "DOWNLOAD_DELAY": 2,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 1, "AUTOTHROTTLE_ENABLED": True,
        "CLOSESPIDER_PAGECOUNT": 30, "DOWNLOAD_TIMEOUT": 30,
        "RETRY_TIMES": 1, "TELNETCONSOLE_ENABLED": False,
    }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.seen = set()

    def parse(self, response):
        for listing in response.css(".job-list-item"):
            title = " ".join(t.strip() for t in listing.css("h6.job-title ::text").getall() if t.strip())
            company = " ".join(t.strip() for t in listing.css(".company-name ::text").getall() if t.strip())
            href = listing.css("a.overlay-link::attr(href)").get()
            if not (title and company and href):
                continue
            parts = urlsplit(response.urljoin(href))
            if parts.scheme != "https" or parts.hostname != "dev.bg":
                continue
            url = parts._replace(fragment="").geturl()
            if url in self.seen:
                continue
            self.seen.add(url)
            badges = listing.css(".badge ::text").getall()
            city = "Sofia" if any(t.strip() in {"София", "Sofia"} for t in badges) else ""
            yield {"title": title, "company": company, "city": city,
                   "location": location_from_badges(badges),
                   "url": url}
        next_url = response.css('a[rel="next"]::attr(href), a.next.page-numbers::attr(href)').get()
        if next_url:
            yield response.follow(next_url, self.parse)
