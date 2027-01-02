# LinkedIn Ad Library API for Python

![LinkedIn Ad Library in Python](assets/header.png)

Get the ads of any company on LinkedIn in Python and save them to CSV: ad copy, every image, video, format, landing page and payer, plus run dates, impressions by country and targeting for ads shown in the EU or Brazil. You can search by company or keyword, and get a Telegram alert for each new ad of a competitor.

The data comes from the public [LinkedIn Ad Library](https://www.linkedin.com/ad-library), through the [LinkedIn Ads Library Scraper](https://apify.com/data_xplorer/linkedin-ad-library-scraper?fpr=6vi1cs) Actor on Apify. No LinkedIn account, no cookies, no proxy to set up: 30 ads take about 10 seconds.

> Click **Watch > Custom > Releases** at the top of this page to be notified when the Actor gets new features. See the [changelog](CHANGELOG.md).

## What you can do

| Task | Command |
| --- | --- |
| Ads of several companies | `python linkedin_ads.py --company hubspot salesforce` |
| Ads about a topic, in one country | `python linkedin_ads.py --keyword "clean energy" --country FR` |
| Ads of a company about a topic | `python linkedin_ads.py --company hubspot --keyword AI --country FR DE` |
| Only the last 30 days | `python linkedin_ads.py --company hubspot --last-30-days` |
| One ad, or your own Ad Library search | `python linkedin_ads.py --url "https://www.linkedin.com/ad-library/detail/1680419333"` |
| Alert for each new ad of a competitor | `python linkedin_ads.py --company hubspot --alert` |

## Quick start

You need Python 3.9+ and an [Apify](https://apify.com?fpr=6vi1cs) account (the free plan includes monthly credits).

```bash
git clone https://github.com/dataxplore19/linkedin-ad-library-api-python.git
cd linkedin-ad-library-api-python
pip install -r requirements.txt
export APIFY_TOKEN="your_apify_token"
python linkedin_ads.py --company hubspot salesforce --max 5
```

Console (after the log of the run):

```
hubspot: 5 ads found, 5 new, added to linkedin_ads.csv
salesforce: 5 ads found, 5 new, added to linkedin_ads.csv
```

## Options

- `--company`: one or more companies, as written in `linkedin.com/company/<name>`.
- `--keyword`: one or more words or phrases to find in the ads. With `--company`, they combine: the ads of this company that mention this keyword.
- `--payer`: only ads paid by this company or person.
- `--url`: links copied from the LinkedIn Ad Library (a search with your own filters, or one ad).
- `--country`: one or more 2-letter country codes (`FR`, `DE`, `US`...), for all searches except `--url`.
- `--last-30-days`: only ads of the last 30 days, for all searches except `--url`.
- `--max`: maximum ads per search or link (default 30).
- `--alert`: sends each new ad to Telegram, or prints it. The first run only fills the CSV; the next runs alert on what is new.
- `--out`: CSV file (default `linkedin_ads.csv`).

Telegram alerts need two environment variables:

```bash
export TELEGRAM_TOKEN="your_bot_token"
export TELEGRAM_CHAT_ID="your_chat_id"
```

## Data saved for each ad

| Column | Content |
| --- | --- |
| `search` | The company, keyword or link that found the ad |
| `id`, `adUrl` | Ad ID and its page in the LinkedIn Ad Library |
| `advertiser`, `advertiserPage`, `paidBy` | Who shows the ad, its LinkedIn page, and who paid for it |
| `type` | Single Image Ad, Video Ad, Document Ad, LinkedIn Article Ad... |
| `headline`, `text`, `button` | Headline, ad copy and button |
| `image` | Main creative: image, video poster or document cover |
| `images` | Every image, one per line: carousel cards, document pages |
| `video` | Video file (MP4), for video ads |
| `landingPage` | Destination link, when the ad has one |
| `start`, `end` | First and last day of the ad (EU and Brazil ads) |
| `impressions` | Range, for example `10k-50k` (EU and Brazil ads) |
| `countries` | Share of impressions by country (EU and Brazil ads) |
| `targeting` | Language, location and audience criteria (EU and Brazil ads) |

LinkedIn publishes dates, impressions and targeting only for ads shown in the European Union or in Brazil. For the other ads, these columns are empty. Add `--country FR` (or another EU country, or `BR`) to get ads with the full details.

Ads append to the CSV and are de-duplicated by ID, so you can run the script as often as you like. Each run is billed for the ads it reads, including those you already have.

## Run it on a schedule

Follow a competitor with cron, every morning:

```bash
0 8 * * * cd /path/to/linkedin-ad-library-api-python && APIFY_TOKEN=your_apify_token /usr/bin/python3 linkedin_ads.py --company hubspot --last-30-days --alert
```

## Use the data in pandas or with an LLM

```python
import pandas as pd

df = pd.read_csv("linkedin_ads.csv")
print(df.groupby(["advertiser", "type"]).size())

copies = df["text"].dropna().tolist()   # for a summary of a competitor's messages
```

## Other tools

- [linkedin-ad-library-api-node](https://github.com/dataxplore19/linkedin-ad-library-api-node): this script in Node.js
- [facebook-ads-library-api-python](https://github.com/dataxplore19/facebook-ads-library-api-python): the same for Facebook and Instagram ads
- [tiktok-ads-library-api-python](https://github.com/dataxplore19/tiktok-ads-library-api-python): the same for TikTok ads

## FAQ

### Is there an official LinkedIn Ad Library API?

LinkedIn has one, and access has to be requested. This script is the simple alternative for public ads.

### Do I need a LinkedIn account?

No. The LinkedIn Ad Library is public.

### Can I get the ad spend?

No. LinkedIn publishes impression ranges, never amounts.

### Can an AI agent use it?

Yes. See [AGENTS.md](AGENTS.md). The Actor is also available to AI assistants through the [Apify MCP server](https://mcp.apify.com?tools=data_xplorer/linkedin-ad-library-scraper).

## Disclosure

I am the author of the LinkedIn Ads Library Scraper Actor used by this script. Links to apify.com in this repository are referral links: if you create an Apify account through them, I may earn a commission at no cost to you.

## License

MIT
