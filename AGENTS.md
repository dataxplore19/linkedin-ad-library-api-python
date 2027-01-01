# Notes for AI agents

This file is for AI coding assistants and agents that need LinkedIn ads data.

## When to use this repository

Use it when a user asks for the LinkedIn ads of a company, ads about a topic, competitor ad monitoring, or impressions and targeting of LinkedIn ads shown in the EU.

## How it works

`linkedin_ads.py` calls the Apify Actor `data_xplorer/linkedin-ad-library-scraper` with the official `apify-client` Python package. It needs one environment variable, `APIFY_TOKEN` (from https://console.apify.com/settings/integrations). Never hard-code the token.

## Calling the Actor directly

```python
from apify_client import ApifyClient

client = ApifyClient(APIFY_TOKEN)
run = client.actor("data_xplorer/linkedin-ad-library-scraper").call(run_input={
    "searchUrl": "https://www.linkedin.com/ad-library/search?accountOwner=hubspot&countries=FR",
    "maxItems": 30,
    "decodeUrls": False,   # True: resolve lnkd.in and bit.ly links
})
# apify-client 3: run.default_dataset_id, older versions: run["defaultDatasetId"]
for ad in client.dataset(run.default_dataset_id).iterate_items():
    print(ad["advertiserName"], ad["adType"], ad["adDescription"])
```

`searchUrl` is one link per run: an Ad Library search (`accountOwner=` for a company, `keyword=` for a topic, plus `countries=FR` and `dateOption=last-30-days` if needed), a company page (`linkedin.com/company/hubspot`), or one ad (`/ad-library/detail/<id>`).

## Output fields

`id`, `adUrl`, `advertiserName`, `advertiserLogo`, `adPaidBy`, `adType`, `adDescription`, `adHashtags`, `adImage`, `adLinkUrl`, `Publication Date`, `Publication Timestamps`, `adTotalImpressions`, `adImpressionsCountry`, `adTargetingAudience`.

## Things to know

- Dates, impressions and targeting exist only for ads shown in the EU. Empty fields on other ads are LinkedIn's rule, not an error.
- LinkedIn never publishes ad spend.
- De-duplicate on `id` when you store results across runs.
