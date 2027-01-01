"""LinkedIn Ad Library in Python: ads of any company or about any keyword, export to CSV, alerts on new ads.

Gets the data through the Apify Actor data_xplorer/linkedin-ad-library-scraper: ad copy, creative, format,
landing page, payer and, for ads shown in the EU, run dates, impressions by country and targeting.

Examples:
    python linkedin_ads.py --company hubspot salesforce --max 30
    python linkedin_ads.py --keyword "clean energy" --country FR --last-30-days
    python linkedin_ads.py --url "https://www.linkedin.com/ad-library/detail/1680419333"
    python linkedin_ads.py --company hubspot --alert      # run it every day for alerts
"""
import argparse
import csv
import os
from pathlib import Path
from urllib.parse import urlencode

import requests
from apify_client import ApifyClient

ACTOR = "data_xplorer/linkedin-ad-library-scraper"
SEARCH = "https://www.linkedin.com/ad-library/search?"
FIELDS = ["search", "id", "advertiser", "paidBy", "type", "text", "image", "landingPage",
          "start", "end", "impressions", "countries", "targeting", "adUrl"]


def build_searches(args):
    """One Ad Library link per company, keyword or URL: {name: link}."""
    filters = {}
    if args.country:
        filters["countries"] = args.country.upper()
    if args.last_30_days:
        filters["dateOption"] = "last-30-days"
    searches = {c: SEARCH + urlencode({"accountOwner": c, **filters}) for c in args.company}
    searches.update({k: SEARCH + urlencode({"keyword": k, **filters}) for k in args.keyword})
    searches.update({u: u for u in args.url})
    return searches


def to_row(search, ad):
    dates = {k: v for d in ad.get("Publication Date") or [] for k, v in d.items()}
    return {
        "search": search,
        "id": ad["id"],
        "advertiser": ad.get("advertiserName"),
        "paidBy": ad.get("adPaidBy"),
        "type": ad.get("adType"),
        "text": ad.get("adDescription"),
        "image": ad.get("adImage"),
        "landingPage": ad.get("adLinkUrl"),
        "start": dates.get("start"),
        "end": dates.get("end"),
        "impressions": ad.get("adTotalImpressions"),
        "countries": "; ".join(f"{c['country']} {c['percentage']}" for c in ad.get("adImpressionsCountry") or []),
        "targeting": "; ".join(f"{t['type']}: {t['value']}" + (f" ({t['status']})" if t.get("status") else "")
                               for t in ad.get("adTargetingAudience") or []),
        "adUrl": ad.get("adUrl"),
    }


def notify(text):
    """Telegram message if TELEGRAM_TOKEN and TELEGRAM_CHAT_ID are set, console otherwise."""
    token, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        print(text)
        return
    requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                  json={"chat_id": chat, "text": text, "disable_web_page_preview": True}, timeout=30)


def main():
    parser = argparse.ArgumentParser(description="LinkedIn Ad Library in Python, via Apify.")
    parser.add_argument("--company", nargs="*", default=[], help="company names as in linkedin.com/company/<name>")
    parser.add_argument("--keyword", nargs="*", default=[], help="words to find in the ads")
    parser.add_argument("--url", nargs="*", default=[], help="LinkedIn Ad Library links (a search or one ad)")
    parser.add_argument("--country", help="2-letter country code, e.g. FR, DE, US")
    parser.add_argument("--last-30-days", action="store_true", help="only ads of the last 30 days")
    parser.add_argument("--max", type=int, default=30, help="max ads per company, keyword or link")
    parser.add_argument("--alert", action="store_true", help="send each new ad to Telegram (or print it)")
    parser.add_argument("--out", default="linkedin_ads.csv")
    args = parser.parse_args()
    searches = build_searches(args)
    if not searches:
        parser.error("give at least one --company, --keyword or --url")

    out = Path(args.out)
    seen = set()
    if out.exists():
        with out.open(encoding="utf-8") as fh:
            seen = {row["id"] for row in csv.DictReader(fh)}
    first_run = not seen

    client = ApifyClient(os.environ["APIFY_TOKEN"])
    new_file = not out.exists()
    with out.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        for name, link in searches.items():
            run = client.actor(ACTOR).call(run_input={"searchUrl": link, "maxItems": args.max})
            # Recent versions of apify-client return an object, older ones a dictionary.
            dataset_id = run["defaultDatasetId"] if isinstance(run, dict) else run.default_dataset_id
            ads = list(client.dataset(dataset_id).iterate_items())
            new = [ad for ad in ads if ad.get("id") and ad["id"] not in seen]
            for ad in new:
                seen.add(ad["id"])
                row = to_row(name, ad)
                writer.writerow(row)
                if args.alert and not first_run:
                    notify(f"New LinkedIn ad from {row['advertiser']}\n{(row['text'] or '')[:200]}\n{row['adUrl']}")
            print(f"{name}: {len(ads)} ads found, {len(new)} new, added to {out}")
    if args.alert and first_run:
        print("First run: ads saved without alerts. The next runs alert on new ads only.")


if __name__ == "__main__":
    main()
