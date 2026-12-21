# app-review-alerts

Get new low-star **App Store reviews** posted to Slack, for any app, in many countries. One standard-library Python file, no API key, no scraping: it reads Apple's public customer-review RSS feed.

```bash
python3 review_alerts.py 389801252 --countries us gb de fi --max-stars 2 --webhook https://hooks.slack.com/services/XXX
```

- First run records the current reviews as a baseline (no flood of old alerts).
- Every later run alerts only on reviews it has not seen (`seen.json`) with `--max-stars` or fewer stars.
- No `--webhook` (or `SLACK_WEBHOOK` env var): prints to the terminal.
- The app id is the number in the store URL: `apps.apple.com/us/app/instagram/id389801252`.

Run it daily from cron: `0 8 * * * cd /path && python3 review_alerts.py 389801252 --countries us gb de`.

## Limits

Apple exposes only the most recent ~500 reviews per app and country (50 per page), enough for monitoring, not for full history. The script reads 2 pages (about 100 reviews) per country per run, so run it at least daily for busy apps.

## Want it hosted, with ratings history and more countries?

[App Store Reviews & Ratings Monitor on Apify](https://apify.com/wikssq/app-store-reviews-multi-country?fpr=github-examples) does the same without a server: many countries in one run, an `onlyNew` mode, rating snapshots per country, and app search by name. Pay per result (about $0.0003 per review). Call it from the Apify scheduler, n8n, Make, Zapier or an MCP client.

## Support

Free and MIT licensed. If it saved you time: https://buymeacoffee.com/wikssq
