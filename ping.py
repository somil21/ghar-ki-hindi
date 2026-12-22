"""Tells Bing and the other IndexNow search engines about new pages, after the site has been published.
Daily: pages dated in the last 3 days. `ping.py all`: every page. The key is public by design: it only proves
that whoever sends the list can also put a file on this site."""
import datetime as dt, json, sys, time, urllib.error, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
R = Path(__file__).parent; C = json.loads((R / "config.json").read_text("utf-8")); BASE = C["site"].rstrip("/"); KEY = C["indexnow_key"]
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
def pages(everything, today):
    rows = [(u.findtext(NS + "loc"), dt.date.fromisoformat(u.findtext(NS + "lastmod"))) for u in ET.parse(R / "public/sitemap.xml").getroot()]
    return [u for u, d in rows if everything or (today - d).days < 3]
def ok(url):
    try:
        with urllib.request.urlopen(url, timeout=20) as r: return r.status == 200
    except (urllib.error.URLError, TimeoutError): return False
def main():
    todo = pages("all" in sys.argv, dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).date())
    if not todo: return print("no new pages to announce")
    need = [f"{BASE}/{KEY}.txt", *[u for u in todo if "/sheets/" in u][-6:]]
    for _ in range(20):                       # the new version takes a minute or two to appear
        if all(ok(u) for u in need): break
        time.sleep(15)
    else: sys.exit("the new pages are not live yet, so nothing was announced")
    body = json.dumps({"host": BASE.split("/")[2], "key": KEY, "keyLocation": need[0], "urlList": todo}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", body, {"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r: print(f"{len(todo)} pages announced, answer {r.status}")
    except urllib.error.HTTPError as x: sys.exit(f"search engines refused the list: {x.code}")
if __name__ == "__main__": main()
