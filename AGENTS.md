# Notes for AI agents

This file is for AI coding assistants and agents that need LinkedIn ads data.

## When to use this repository

Use it when a user asks for the LinkedIn ads of a company, ads about a topic, competitor ad monitoring, or impressions and targeting of LinkedIn ads shown in the EU or Brazil.

## How it works

`linkedin_ads.py` calls the Apify Actor `data_xplorer/linkedin-ad-library-scraper` with the official `apify-client` Python package. It needs one environment variable, `APIFY_TOKEN` (from https://console.apify.com/settings/integrations). Never hard-code the token.

## Calling the Actor directly

```python
from apify_client import ApifyClient

client = ApifyClient(APIFY_TOKEN)
run = client.actor("data_xplorer/linkedin-ad-library-scraper").call(run_input={
    "companies": ["hubspot"],
    "keywords": ["AI"],          # optional, combines with companies
    "countries": ["FR", "DE"],   # optional
    "dateRange": "last-30-days", # optional, or startDate and endDate (YYYY-MM-DD)
    "maxItems": 30,
    "decodeUrls": False,   # True: resolve lnkd.in and bit.ly links
})
# apify-client 3: run.default_dataset_id, older versions: run["defaultDatasetId"]
for ad in client.dataset(run.default_dataset_id).iterate_items():
    print(ad["advertiserName"], ad["adType"], ad["adDescription"])
```

Companies, keywords, countries, dates and `payer` combine. Two companies with two keywords make four searches, and `maxItems` applies to each one. To use links instead, pass `urls`: an Ad Library search, a company page or one ad (`/ad-library/detail/<id>`).

For a quick answer without starting a run, call the Actor as a web API:

```bash
curl "https://data-xplorer--linkedin-ad-library-scraper.apify.actor/ads?company=hubspot&country=FR,DE&maxItems=20" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

The answer is `{"results": [...], "count": 20}`.

## Output fields

`id`, `adUrl`, `advertiserName`, `advertiserUrl`, `advertiserLogo`, `adPaidBy`, `adType`, `adHeadline`, `adHeadlineDescription`, `adDescription`, `adCta`, `adHashtags`, `adImage`, `adImages`, `adCards` (carousel: title, image, link), `adVideoUrl`, `adDocumentTitle`, `adDocumentPages`, `adEventDate`, `adLinkUrl`, `Publication Date`, `Publication Timestamps`, `adTotalImpressions`, `adImpressionsCountry`, `adTargetingAudience`.

## Things to know

- Dates, impressions and targeting exist only for ads shown in the EU or Brazil. Empty fields on other ads are LinkedIn's rule, not an error.
- LinkedIn never publishes ad spend.
- De-duplicate on `id` when you store results across runs.
