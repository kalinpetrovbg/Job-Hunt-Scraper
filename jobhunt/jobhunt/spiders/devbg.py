"""Extract a current snapshot, without storing history or sending mail."""
from urllib.parse import urlsplit
import json
from datetime import datetime, timezone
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
        "CLOSESPIDER_PAGECOUNT": 150, "DOWNLOAD_TIMEOUT": 30,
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
            row = {"title": title, "company": company, "city": city,
                   "location": location_from_badges(badges), "url": url}
            logo = listing.css("img.company-logo, .company-logo img").xpath("@data-src | @src").get()
            if logo:
                row["company_logo"] = response.urljoin(logo)
            yield response.follow(url, self.parse_detail, cb_kwargs={"row": row}, errback=self.detail_error)
        next_url = response.css('a[rel="next"]::attr(href), a.next.page-numbers::attr(href)').get()
        if next_url:
            yield response.follow(next_url, self.parse)

    def detail_error(self, failure):
        yield failure.request.cb_kwargs["row"]

    def parse_detail(self, response, row):
        for raw in response.css('script[type="application/ld+json"]::text').getall():
            try:
                data = json.loads(raw)
            except ValueError:
                continue
            nodes = data if isinstance(data, list) else data.get("@graph", [data]) if isinstance(data, dict) else []
            for node in nodes:
                if not isinstance(node, dict) or node.get("@type") != "JobPosting":
                    continue
                if isinstance(node.get("datePosted"), str):
                    row["posted_at"] = node["datePosted"]
                org = node.get("hiringOrganization") or {}
                logo = org.get("logo") if isinstance(org, dict) else None
                if isinstance(logo, dict):
                    logo = logo.get("url")
                if isinstance(logo, str):
                    row["company_logo"] = response.urljoin(logo)
        if not row.get("posted_at"):
            date = response.css('time[datetime]::attr(datetime), meta[itemprop="datePosted"]::attr(content)').get()
            if date:
                row["posted_at"] = date
        if not row.get("posted_at"):
            age = response.xpath('//*[contains(text(),"Публикувана преди")]/text()').get()
            if age:
                row["posted_label"] = age.strip()
        if not row.get("company_logo"):
            logo = response.css("img.company-logo, .company-logo img").xpath("@data-src | @src").get()
            if logo:
                row["company_logo"] = response.urljoin(logo)
        skills = {}
        for link in response.css('a[href*="/skill/"]'):
            img = link.css("img")
            name = img.attrib.get("alt", "").strip() if img else ""
            name = name or " ".join(link.css("::text").getall()).strip() or link.attrib.get("title", "").strip()
            if not name:
                continue
            icon = img.attrib.get("data-src") or img.attrib.get("src") if img else None
            skills[name.casefold()] = {"name": name, "icon": response.urljoin(icon) if icon else ""}
        # DEV.BG also renders requirements as standalone images and category links.
        headings = response.xpath('//*[self::h2 or self::h3 or self::h4 or self::h5 or self::h6][contains(normalize-space(.), "Tech Stack")]')
        for heading in headings:
            for scope in heading.xpath('following-sibling::*[1] | parent::*[count(.//h1 | .//h2 | .//h3 | .//h4 | .//h5 | .//h6)=1]'):
                for img in scope.css("img"):
                    name = (img.attrib.get("alt") or img.attrib.get("title") or "").strip()
                    icon = img.attrib.get("data-src") or img.attrib.get("src")
                    if name and icon and name.casefold() not in {"image", "logo", "icon"}:
                        skills[name.casefold()] = {"name": name, "icon": response.urljoin(icon)}
                for link in scope.css('a[href*="/jobs/"], a[href*="/skill/"]'):
                    img = link.css("img")
                    name = (img.attrib.get("alt", "") if img else "").strip() or link.attrib.get("title", "").strip()
                    if not name:
                        slug = urlsplit(link.attrib.get("href", "")).path.rstrip("/").split("/")[-1]
                        if slug == "python":
                            name = "Python"
                    if name:
                        icon = (img.attrib.get("data-src") or img.attrib.get("src")) if img else None
                        skills[name.casefold()] = {"name": name, "icon": response.urljoin(icon) if icon else ""}
        if skills:
            row["tech_stack"] = list(skills.values())
        yield row
