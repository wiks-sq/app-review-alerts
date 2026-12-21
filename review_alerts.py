#!/usr/bin/env python3
"""Send new low-star App Store reviews to Slack (or stdout).
Usage: python3 review_alerts.py 389801252 --countries us gb de fi --max-stars 2 [--webhook URL]
Uses Apple's public customer-review RSS feed. Standard library only. Remembers seen reviews in seen.json."""
import sys, json, argparse, urllib.request, os

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "app-review-alerts/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def reviews(app_id, country, pages=2):
    for p in range(1, pages + 1):
        url = f"https://itunes.apple.com/{country}/rss/customerreviews/page={p}/id={app_id}/sortby=mostrecent/json"
        try:
            entries = get(url).get("feed", {}).get("entry", [])
        except Exception:
            break
        if isinstance(entries, dict):
            entries = [entries]
        for e in entries:
            if "im:rating" not in e:      # first entry is the app itself
                continue
            yield dict(id=e["id"]["label"], country=country, stars=int(e["im:rating"]["label"]),
                       title=e["title"]["label"], text=e["content"]["label"],
                       author=e["author"]["name"]["label"], version=e["im:version"]["label"])

def post_slack(hook, msg):
    data = json.dumps({"text": msg}).encode()
    urllib.request.urlopen(urllib.request.Request(hook, data, {"Content-Type": "application/json"}), timeout=30)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("app_id")
    ap.add_argument("--countries", nargs="+", default=["us"])
    ap.add_argument("--max-stars", type=int, default=2)
    ap.add_argument("--webhook", default=os.environ.get("SLACK_WEBHOOK"))
    ap.add_argument("--state", default="seen.json")
    a = ap.parse_args()
    seen = set(json.load(open(a.state))) if os.path.exists(a.state) else set()
    first_run = not seen
    new = 0
    for c in a.countries:
        for r in reviews(a.app_id, c):
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if first_run or r["stars"] > a.max_stars:
                continue
            new += 1
            msg = f"{'★'*r['stars']}{'☆'*(5-r['stars'])} [{c.upper()}] v{r['version']} {r['title']}\n{r['text'][:500]}"
            post_slack(a.webhook, msg) if a.webhook else print(msg, "\n")
    json.dump(sorted(seen), open(a.state, "w"))
    print(f"{new} new low-star reviews" + (" (first run only records the baseline)" if first_run else ""), file=sys.stderr)

if __name__ == "__main__":
    main()
