"""Builds the website into public/. Every sheet has a day number; it appears once that many
days have passed since the launch date in config.json. Running it late or twice changes nothing."""
import datetime as dt, html, json, os, shutil
from pathlib import Path
R = Path(__file__).parent; OUT = R / "public"
C = json.loads((R / "config.json").read_text("utf-8")); BASE = C["site"].rstrip("/"); PATH = "/" + BASE.split("/", 3)[3] if BASE.count("/") > 2 else ""
IST = dt.timezone(dt.timedelta(hours=5, minutes=30)); LAUNCH = dt.date.fromisoformat(C["launch"])
today = dt.date.fromisoformat(os.environ["TODAY"]) if os.getenv("TODAY") else dt.datetime.now(IST).date()
ALL = json.loads((R / "catalog.json").read_text("utf-8"))
LIVE = [{**s, "date": LAUNCH + dt.timedelta(days=s["day"])} for s in ALL if LAUNCH + dt.timedelta(days=s["day"]) <= max(today, LAUNCH)]
CATS = ["Charts", "Letters", "Picture words", "Word searches", "Numbers", "Speaking", "Games", "Cards to colour"]
CATTEXT = {"Charts": "For the fridge or the bedroom wall.", "Letters": "Trace it, write it, then find it.", "Picture words": "Hindi, English letters and meaning together.",
           "Word searches": "Answers are on the second page.", "Numbers": "Digits and number names.", "Speaking": "For real calls with real grandparents.", "Games": "Hindi without noticing.", "Cards to colour": "Big outline letters to colour and give."}
e = lambda s: html.escape(str(s), quote=True)
BUY = C["buy_url"] and C["buy_url"] + ("&" if "?" in C["buy_url"] else "?") + "utm_source=gharkihindi"

def page(path, title, desc, body, img=None, ld=None, script=False):
    url = f"{BASE}/{path}"; img = f"{BASE}/{img or 'assets/share.jpg'}"
    ver = "".join(f'<meta name="{n}" content="{e(C[k])}">' for n, k in (("p:domain_verify", "pinterest_verify"), ("google-site-verification", "google_verify")) if C[k])
    ldj = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ""
    t = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">{ver}
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{img}"><meta property="og:url" content="{url}"><meta property="og:type" content="website"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{PATH}/assets/icon.svg" type="image/svg+xml"><link rel="alternate" type="application/rss+xml" title="New Hindi worksheets" href="{BASE}/feed.xml"><link rel="preload" href="{PATH}/assets/fonts/baloo-2-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{PATH}/assets/site.css">{ldj}</head>
<body><header><div class="w"><a class="logo" href="{PATH}/">Ghar Ki Hindi</a><nav><a href="{PATH}/#sheets">Free sheets</a><a href="{PATH}/name/">Name in Hindi</a><a href="{PATH}/workbook/">The workbook</a></nav></div></header>
{body}
<footer><div class="w">Ghar Ki Hindi makes Hindi reading and writing sheets for children growing up with English. Free sheets are for home and classroom use. <a href="{PATH}/about/">About and privacy</a></div></footer>{f'<script src="{PATH}/assets/name.js" defer></script>' if script else ''}</body></html>"""
    f = OUT / path; f = f / "index.html" if path == "" or path.endswith("/") else f
    f.parent.mkdir(parents=True, exist_ok=True); f.write_text(t, "utf-8")

def card(s): return f'<a class="c" href="{PATH}/sheets/{s["slug"]}/"><div class="im"><img src="{PATH}/sheets/{s["slug"]}/preview.webp" alt="{e(s["title"])}, printable page" loading="lazy" width="1071" height="1515"></div><h3>{e(s["short"])}</h3><p>{s["pages"]} page{"s" if s["pages"] > 1 else ""}, free PDF</p></a>'
def button(label): return f'<a class="btn" href="{e(BUY)}">{label}</a>' if BUY else '<p><b>Coming soon.</b></p>'
def book(): return f"""<div class="book"><div class="w"><img src="{PATH}/assets/samples/01.webp" alt="Cover of the Ghar Ki Hindi workbook" width="794" height="1123" loading="lazy"><div><h2>Want the whole journey in one file?</h2><p>The Ghar Ki Hindi workbook goes from the first letter to reading short stories. It is made for children who think in English, and for parents who may not read Hindi themselves.</p><ul><li>All 13 vowels and 39 consonants, one page each</li><li>All the vowel signs (matras), with practice and answers</li><li>14 word themes, 14 puzzles, 8 short stories</li><li>Phrases for calling Dadi and Nani, flashcards and a certificate</li></ul><a class="btn" href="{PATH}/workbook/">See inside the workbook</a></div></div></div>"""
def tool(): return f"""<div class="tool" data-name-tool data-base="{PATH}"><label for="nm">Type your child’s name</label><input id="nm" autocomplete="off" maxlength="30" placeholder="Aarav"><div class="pv"></div><p class="note" aria-live="polite"></p><button class="btn">Print a tracing sheet</button></div>"""

def build():
    shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(); shutil.copytree(R / "assets", OUT / "assets"); (OUT / ".nojekyll").touch()
    # home
    newest = [s for s in sorted(LIVE, key=lambda s: (-s["day"], ALL.index(next(a for a in ALL if a["slug"] == s["slug"]))))][:5]
    secs = "".join(f'<h2 style="margin-top:46px">{c}</h2><p class="small">{CATTEXT[c]}</p><div class="grid">{"".join(card(s) for s in LIVE if s["cat"] == c)}</div>' for c in CATS if any(s["cat"] == c for s in LIVE))
    page("", "Free Hindi worksheets for children who speak English | Ghar Ki Hindi", "Free printable Hindi worksheets with English letters and meanings on every page, so parents who cannot read Hindi can teach it too. Print your child’s name in Hindi.",
         f"""<div class="hero"><div class="w"><div><h1>Teach your child Hindi, even if you can’t read it yourself</h1><p>Free printable sheets. Every Hindi word comes with its sound in English letters and its meaning, so you always know what you are looking at.</p></div>{tool()}</div></div>
<div class="w"><section id="sheets"><h2>Newest sheets</h2><div class="grid">{"".join(card(s) for s in newest)}</div>{secs}</section></div>{book()}""", script=True,
         ld={"@context": "https://schema.org", "@type": "WebSite", "name": "Ghar Ki Hindi", "url": BASE + "/"})
    # sheets
    for s in LIVE:
        d = OUT / "sheets" / s["slug"]; shutil.copytree(R / "library" / s["slug"], d)
        same = [x for x in LIVE if x["cat"] == s["cat"] and x["slug"] != s["slug"]]; i = next(k for k, x in enumerate(LIVE) if x["slug"] == s["slug"])
        rel = (same[i % max(1, len(same)):] + same)[:3] + [x for x in LIVE if x["cat"] != s["cat"]][i % 7:i % 7 + 2]; rel = list({x["slug"]: x for x in rel}.values())[:5]
        words = "".join(f"<tr><td lang='hi'>{e(h)}</td><td><b>{e(r)}</b></td><td>{e(m)}</td></tr>" for h, r, m in s["words"])
        tab = f'<h2>{"Word on this sheet" if len(s["words"]) == 1 else "Words on this sheet"}</h2><div class="{"scroll" if len(s["words"]) > 14 else ""}"><table><tr><th>Hindi</th><th>Say it</th><th>Meaning</th></tr>{words}</table></div>' if words else ""
        tips = "<h2>How to use it</h2><ul style='padding-left:20px'>" + "".join(f"<li>{e(t)}</li>" for t in s["tips"]) + "</ul>"
        page(f"sheets/{s['slug']}/", f"{s['title']}: free printable PDF | Ghar Ki Hindi", s["desc"],
             f"""<div class="w"><div class="sheet"><div class="pv"><img src="{PATH}/sheets/{s['slug']}/preview.webp" alt="Preview of {e(s['title'])}" width="1071" height="1515"></div><div><p class="crumb"><a href="{PATH}/#sheets">Free sheets</a> / {s['cat']}</p><h1 style="font-size:clamp(30px,4.4vw,44px)">{e(s['title'])}</h1><p style="margin-top:14px;font-size:19px">{e(s['desc'])}</p>
<div class="dl"><a class="btn" href="{s['slug']}-a4.pdf">Download A4 PDF</a><a class="btn two" href="{s['slug']}-letter.pdf">US Letter PDF</a></div><p class="small">{s['pages']} page{"s" if s["pages"] > 1 else ""}. No sign-up. Print as many as you like for home or class.</p>{tips}{tab}</div></div>
<section><h2>Print these next</h2><div class="grid">{"".join(card(x) for x in rel)}</div></section></div>{book()}""", img=f"sheets/{s['slug']}/pin.jpg",
             ld={"@context": "https://schema.org", "@type": "LearningResource", "name": s["title"], "description": s["desc"], "inLanguage": ["hi", "en"], "learningResourceType": "Worksheet", "isAccessibleForFree": True, "datePublished": s["date"].isoformat(), "image": f"{BASE}/sheets/{s['slug']}/pin.jpg", "url": f"{BASE}/sheets/{s['slug']}/"})
    # name tool
    page("name/", "Your child’s name in Hindi: free tracing sheet | Ghar Ki Hindi", "Type a name in English, see it in Hindi, and print a dotted tracing sheet. Free, and nothing you type leaves your device.",
         f"""<div class="hero"><div class="w"><div><h1>Your child’s name in Hindi</h1><p>Type a name, see it in Hindi letters, and print a page to trace. It is the first word most children want to write.</p></div>{tool()}</div></div><div class="w text"><h2>Is the spelling right?</h2><p>For about 150 common names and surnames we use the usual Hindi spelling. For any other name we make a best guess from the English letters and tell you so. Hindi spelling follows sound, and English spelling often hides it, so please check a guess with someone who reads Hindi.</p><h2>Can I type Hindi?</h2><p>Yes. If you type or paste the name in Hindi letters, the sheet uses exactly what you typed.</p><h2>Do you keep the name?</h2><p>No. The page works inside your browser and sends nothing anywhere.</p></div>{book()}""", script=True)
    # workbook
    sam = sorted((R / "assets/samples").glob("*.webp"))
    page("workbook/", "Hindi workbook for children who speak English (PDF) | Ghar Ki Hindi", "A 172-page printable Hindi workbook that starts from English: letters, matras, words, stories and phrases for calling grandparents. Answers included.",
         f"""<div class="hero"><div class="w"><div><h1>The Ghar Ki Hindi workbook</h1><p>172 printable pages that take a child from the first letter to reading a short story, starting from English.</p><div class="dl">{button(f"Get the PDF, {C['price']}")}</div><p style="font-size:17px">A download you print at home, not a posted book. A4 and US Letter are both included. Outside India, Topmate shows the price in dollars.</p></div><img src="{PATH}/assets/samples/01.webp" alt="Workbook cover" width="794" height="1123" style="max-width:340px;border-radius:8px;margin:auto;box-shadow:0 14px 34px #0b4f5555"></div></div>
<div class="w"><div class="text"><h2>What makes it different</h2><p>Most Hindi workbooks are written for children in India who already speak Hindi. This one is written for a child who speaks English all day and hears Hindi from family. Every word has its sound in English letters and its meaning, so a parent who cannot read Hindi can still sit down and teach it.</p>
<h2>What is inside</h2><ul style="padding-left:20px"><li><b>Letters:</b> 13 vowels and 39 consonants, one page each, with tracing, writing and a find-it game</li><li><b>First words:</b> real words a child can read before learning any vowel signs</li><li><b>Vowel signs (matras):</b> 12 lessons, each using only what the child has already learned</li><li><b>Words around you:</b> 14 picture themes and 14 word searches, plus numbers, days and months</li><li><b>Stories:</b> 8 short stories with questions, and English versions at the back</li><li><b>Call your grandparents:</b> phrases for video calls and a fill-in call card</li><li><b>Extras:</b> answers to everything, a 240-word mini dictionary, flashcards and a certificate</li></ul>
<h2>Good to know</h2><ul style="padding-left:20px"><li>Best for ages 5 to 10. A younger child can enjoy Part 1 with help.</li><li>There is no audio. The sound guide describes each sound in plain English.</li><li>The purchase is for one family. Print it as often as you need for your own children.</li></ul></div>
<h2 style="margin-top:44px">Look inside</h2><div class="sam">{"".join(f'<img src="{PATH}/assets/samples/{p.name}" alt="Sample page from the workbook" loading="lazy" width="794" height="1123">' for p in sam[1:])}</div><div class="dl" style="margin-top:30px">{button(f"Get the PDF, {C['price']}")}</div></div>""", img="assets/share.jpg")
    page("about/", "About and privacy | Ghar Ki Hindi", "Who makes Ghar Ki Hindi and what we do with your data (nothing).",
         """<div class="w text"><h1>About</h1><p>Ghar Ki Hindi is made by Somil Saxena, with help from AI tools for writing and page design. The Hindi is checked against a standard word list before it is published. If you spot a mistake, please tell us and we will fix the sheet.</p><h2>Contact</h2><p>Open an issue on <a href="https://github.com/somil21/ghar-ki-hindi/issues">our GitHub page</a>.</p><h2>Privacy</h2><p>This site has no accounts, no cookies, no ads and no trackers. The name tool runs inside your browser and sends nothing. The site is hosted on GitHub Pages, which keeps ordinary server logs. If you buy the workbook, payment is handled by Topmate under its own privacy policy.</p><h2>Credits</h2><p>Pictures are from Noto Emoji by Google (Apache 2.0). Fonts are Baloo 2, Mukta and Noto Sans Devanagari (SIL Open Font License).</p></div>""")
    page("404.html", "Page not found | Ghar Ki Hindi", "This page does not exist.", f'<div class="w text"><h1>That page is not here</h1><p>It may be a sheet that has not been published yet. <a href="{PATH}/">See all the free sheets</a>.</p></div>')
    # feed and sitemap
    rfc = lambda d: dt.datetime(d.year, d.month, d.day, 9, 0, tzinfo=IST).strftime("%a, %d %b %Y %H:%M:%S %z")
    items = "".join(f"<item><title>{e(s['title'])}</title><link>{BASE}/sheets/{s['slug']}/</link><guid isPermaLink=\"true\">{BASE}/sheets/{s['slug']}/</guid><pubDate>{rfc(s['date'])}</pubDate><description>{e(s['desc'] + ' Free printable PDF.')}</description><enclosure url=\"{BASE}/sheets/{s['slug']}/pin.jpg\" type=\"image/jpeg\" length=\"{(R / 'library' / s['slug'] / 'pin.jpg').stat().st_size}\"/><media:content url=\"{BASE}/sheets/{s['slug']}/pin.jpg\" medium=\"image\" type=\"image/jpeg\"/></item>" for s in sorted(LIVE, key=lambda s: -s["day"]))
    (OUT / "feed.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>Ghar Ki Hindi: free Hindi worksheets</title><link>{BASE}/</link><description>New free Hindi worksheets for children who speak English</description><language>en</language><atom:link href="{BASE}/feed.xml" rel="self" type="application/rss+xml"/>{items}</channel></rss>', "utf-8")
    urls = [("", max(s["date"] for s in LIVE)), ("name/", LAUNCH), ("workbook/", LAUNCH)] + [(f"sheets/{s['slug']}/", s["date"]) for s in LIVE]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{BASE}/{u}</loc><lastmod>{d}</lastmod></url>" for u, d in urls) + "</urlset>", "utf-8")
    if C.get("indexnow_key"): (OUT / f"{C['indexnow_key']}.txt").write_text(C["indexnow_key"], "utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", "utf-8")
    print(f"{today}: {len(LIVE)} of {len(ALL)} sheets live" + ("" if BUY else ", workbook button off (no buy_url)"))
if __name__ == "__main__": build()
