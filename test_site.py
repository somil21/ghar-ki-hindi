"""Checks the site for a range of days before publishing: links, files, feed and the daily schedule."""
import datetime as dt, json, os, re, subprocess, sys, xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
R = Path(__file__).parent; C = json.loads((R/"config.json").read_text("utf-8")); cat = json.loads((R/"catalog.json").read_text("utf-8"))
launch = dt.date.fromisoformat(C["launch"]); PATH = "/" + C["site"].split("/", 3)[3]
last = max(s["day"] for s in cat); days = sorted(s["day"] for s in cat if s["day"])
assert days == list(range(1, last + 1)), "one new sheet on every day"
assert len({s["slug"] for s in cat}) == len(cat)
class L(HTMLParser):
    def __init__(s): super().__init__(); s.u = []; s.noalt = 0
    def handle_starttag(s, t, a):
        a = dict(a); s.u += [a[k] for k in ("href", "src") if a.get(k)]
        if t == "img" and not a.get("alt"): s.noalt += 1
def check(day):
    out = subprocess.run([sys.executable, str(R/"publish.py")], env={**os.environ, "TODAY": str(launch + dt.timedelta(days=day))}, capture_output=True, text=True, check=True).stdout
    P = R/"public"; want = sum(s["day"] <= max(day, 0) for s in cat); live = {p.name for p in (P/"sheets").iterdir()}
    assert len(live) == want, (day, len(live), want)
    for f in P.rglob("*.html"):
        p = L(); p.feed(f.read_text("utf-8")); assert not p.noalt, f
        for u in p.u:
            u = u.split("#")[0].split("?")[0]
            if not u or u.startswith("http") and not u.startswith(C["site"]): continue
            q = P/u.replace(C["site"], "").replace(PATH, "", 1).lstrip("/") if u.startswith(("/", "http")) else f.parent/u
            q = q/"index.html" if u.endswith("/") or q.is_dir() else q
            assert q.exists(), (day, str(f), u)
    it = ET.parse(P/"feed.xml").getroot().findall("channel/item"); assert len(it) == want
    ET.parse(P/"sitemap.xml")
    assert (P/f"{C['indexnow_key']}.txt").read_text() == C["indexnow_key"]
    return {i.findtext("guid") for i in it}
full = "--full" in sys.argv; seen = check(-3)
for d in (range(0, last + 11) if full else (0, (dt.date.today() - launch).days, last + 5)):
    now = check(d)
    if full: assert seen <= now and len(now - seen) == (1 if 1 <= d <= last else 0), d; seen = now
print(f"site checks passed; {len(cat)} sheets, last new one on {launch + dt.timedelta(days=last)}")
