"""LinkedIn Ad Library in Python: ads of any company or about any keyword, export to CSV, alerts on new ads.

Gets the data through the Apify Actor data_xplorer/linkedin-ad-library-scraper: ad copy, creative, format,
landing page, payer and, for ads shown in the EU or Brazil, run dates, impressions by country and targeting.

Examples:
    python linkedin_ads.py --company hubspot salesforce --max 30
    python linkedin_ads.py --keyword "clean energy" --country FR --last-30-days
    python linkedin_ads.py --company hubspot --keyword AI --country FR DE
    python linkedin_ads.py --url "https://www.linkedin.com/ad-library/detail/1680419333"
    python linkedin_ads.py --company hubspot --alert      # run it every day for alerts
"""
import argparse
import csv
import os
from collections import Counter
from pathlib import Path

import requests
from apify_client import ApifyClient

ACTOR = "data_xplorer/linkedin-ad-library-scraper"
FIELDS = ["search", "id", "advertiser", "advertiserPage", "paidBy", "type", "headline", "text", "button",
          "image", "images", "video", "landingPage",
          "start", "end", "impressions", "countries", "targeting", "adUrl"]


def build_input(args):
    """Input of the Actor. Companies and keywords combine, each URL is used as it is."""
    run_input = {"maxItems": args.max}
    if args.url:
        run_input["urls"] = [{"url": u} for u in args.url]
    if args.company:
        run_input["companies"] = args.company
    if args.keyword:
        run_input["keywords"] = args.keyword
    if args.payer:
        run_input["payer"] = args.payer
    if args.country:
        run_input["countries"] = [c.upper() for c in args.country]
    if args.last_30_days:
        run_input["dateRange"] = "last-30-days"
    return run_input


def to_row(search, ad):
    dates = {k: v for d in ad.get("Publication Date") or [] for k, v in d.items()}
    return {
        "search": search,
        "id": ad["id"],
        "advertiser": ad.get("advertiserName"),
        "advertiserPage": ad.get("advertiserUrl"),
        "paidBy": ad.get("adPaidBy"),
        "type": ad.get("adType"),
        "headline": ad.get("adHeadline"),
        "text": ad.get("adDescription"),
        "button": ad.get("adCta"),
        "image": ad.get("adImage"),
        "images": "\n".join(ad.get("adImages") or []),
        "video": ad.get("adVideoUrl"),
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
    parser.add_argument("--keyword", nargs="*", default=[], help="words to find in the ads (combined with --company)")
    parser.add_argument("--url", nargs="*", default=[], help="LinkedIn Ad Library links (a search or one ad)")
    parser.add_argument("--payer", help="only ads paid by this company or person")
    parser.add_argument("--country", nargs="*", default=[], help="2-letter country codes, e.g. FR DE US")
    parser.add_argument("--last-30-days", action="store_true", help="only ads of the last 30 days")
    parser.add_argument("--max", type=int, default=30, help="max ads per search or link")
    parser.add_argument("--alert", action="store_true", help="send each new ad to Telegram (or print it)")
    parser.add_argument("--out", default="linkedin_ads.csv")
    args = parser.parse_args()
    if not (args.company or args.keyword or args.url or args.payer):
        parser.error("give at least one --company, --keyword, --payer or --url")
    run_input = build_input(args)

    out = Path(args.out)
    seen, columns = set(), FIELDS
    if out.exists():
        with out.open(encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            seen = {row["id"] for row in reader}
            columns = reader.fieldnames or FIELDS  # a file from an older version keeps its columns
    first_run = not seen

    client = ApifyClient(os.environ["APIFY_TOKEN"])
    new_file = not out.exists()
    with out.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, extrasaction="ignore")
        if new_file:
            writer.writeheader()
        run = client.actor(ACTOR).call(run_input=run_input)
        # Recent versions of apify-client return an object, older ones a dictionary.
        dataset_id = run["defaultDatasetId"] if isinstance(run, dict) else run.default_dataset_id
        found, added = Counter(), Counter()
        for ad in client.dataset(dataset_id).iterate_items():
            # The Actor names the search only when the run has several.
            name = ad.get("search") or " + ".join(args.company + args.keyword + args.url) or args.payer
            found[name] += 1
            if not ad.get("id") or ad["id"] in seen:
                continue
            seen.add(ad["id"])
            added[name] += 1
            row = to_row(name, ad)
            writer.writerow(row)
            if args.alert and not first_run:
                notify(f"New LinkedIn ad from {row['advertiser']}\n{(row['text'] or '')[:200]}\n{row['adUrl']}")
    for name in found:
        print(f"{name}: {found[name]} ads found, {added[name]} new, added to {out}")
    if not found:
        print("No ads found.")
    if args.alert and first_run:
        print("First run: ads saved without alerts. The next runs alert on new ads only.")


if __name__ == "__main__":
    main()
