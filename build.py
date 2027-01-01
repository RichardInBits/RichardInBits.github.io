#!/usr/bin/env python3
"""Baut die Webseite aus den Texten in inhalt/.   Aufruf: python3 build.py

Neue App: inhalt/<slug>.json nach dem Muster von pure-pomodoro.json anlegen.
Die Texte in bausteine.json gelten für alle Apps.
Der Ordner contact-page/ (alte Seite) wird nie angefasst.
"""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = "https://richardinbits.github.io"
MAIL = '<a href="mailto:purepomodoro@gmail.com">purepomodoro@gmail.com</a>'
WIDE = {"pure-pomodoro", "bible-path", "red-flag"}


def load(name):
    return json.loads((ROOT / "inhalt" / name).read_text(encoding="utf-8"))


APPS, TEXT = load("apps.json"), load("bausteine.json")


def on(color):
    """Schriftfarbe mit dem besseren Kontrast zur App-Farbe."""
    def lin(v):
        return v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    r, g, b = (lin(int(color[i:i + 2], 16) / 255) for i in (1, 3, 5))
    lum = .2126 * r + .7152 * g + .0722 * b
    return "#fff" if 1.05 / (lum + .05) > (lum + .05) / .056 else "#14121c"


def icon(app, lazy=False):
    found = sorted((ROOT / "assets/icons").glob(f"{app['slug']}.*"))
    src = f"/assets/icons/{found[0].name}" if found else app["icon"]
    return f'<img class="ico" src="{src}" alt="" width="512" height="512"{" loading=lazy" if lazy else ""}>'


def store(app):
    return f"https://apps.apple.com/de/app/id{app['id']}"


def page(path, title, desc, main, lang="de", app=None, alternates=None, index=True):
    style = f' style="--c:{app["color"]};--on:{on(app["color"])}"' if app else ' class="plain"'
    legal = ("Impressum", "Datenschutz dieser Webseite") if lang == "de" else ("Legal notice (German)", "Website privacy (German)")
    alt = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{u}">' for l, u in (alternates or {}).items())
    html = f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
{f'<link rel="canonical" href="{SITE}{path}">' if index else '<meta name="robots" content="noindex">'}{alt}
<link rel="icon" href="/favicon.ico">
<link rel="stylesheet" href="/assets/style.css">
</head>
<body{style}>
{main}
<footer><span>{MAIL}</span><nav><a href="/impressum/">{legal[0]}</a><a href="/datenschutz/">{legal[1]}</a></nav></footer>
</body>
</html>
"""
    out = ROOT / (path.strip("/") + "/index.html" if path.endswith("/") else path[1:]).lstrip("/")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(path, "  <-- OFFENE STELLE, noch nicht veröffentlichen" if "<mark>" in html else "")


def nav(lang="de"):
    return f'<nav><a href="/">{"Alle Apps" if lang == "de" else "All apps"}</a><span>Richard Schörner</span></nav>'


def sections(parts, lang, produkt=""):
    """parts: Name eines Bausteins oder [Überschrift, Text]. {name} fügt das Textstück "_name" ein."""
    parts = [TEXT[lang][p] if isinstance(p, str) else p for p in parts]
    html = "\n".join(f"<h2>{h}</h2>{t}" for h, t in parts)
    snippets = {k[1:]: v for k, v in TEXT[lang].items() if k.startswith("_")}
    for key, value in {**snippets, "mail": MAIL, "produkt": produkt}.items():
        html = html.replace("{" + key + "}", value)
    return html


def home(ready):
    tiles = []
    for a in APPS:
        href = f'href="/{a["slug"]}/"' if a["slug"] in ready else f'href="{store(a)}"'
        wide = " wide" if a["slug"] in WIDE else ""
        tiles.append(f'<a class="tile{wide}" style="--t:{a["color"]};--f:{on(a["color"])}" {href}><b>{escape(a["name"])}</b>'
                     f'<span>{escape(a["desc"])}</span>{icon(a, True)}</a>')
    rest = "" if len(ready) == len(APPS) else (
        '<div class="body"><h2>Hilfe und Datenschutz</h2><p>Die App-Seiten entstehen gerade nach und nach. '
        'Hat deine App noch keine eigene Seite, führt die Kachel in den App Store. Die Datenschutzerklärung findest du dann '
        f'<a href="/contact-page/#/datenschutz">auf der bisherigen Seite</a>. Bei Fragen schreib mir an {MAIL}.</p></div>')
    page("/", "Apps von Richard Schörner", "Alle Apps von Richard Schörner, mit Hilfe und Datenschutz.",
         '<main><div class="top"><h1>Apps von Richard</h1><p>Timer, KI-Scanner, Spiele und mehr für iPhone, iPad und Mac.</p></div>'
         f'<div class="tiles">{"".join(tiles)}</div>{rest}</main>')


def app_pages(app, data):
    slug, name = app["slug"], escape(app["name"])
    urls = {"de": f"/{slug}/datenschutz/", "en": f"/{slug}/privacy/"}
    faq = "".join(f"<details><summary>{q}</summary><p>{t}</p></details>" for q, t in data["faq"])
    page(f"/{slug}/", f"{app['name']}: Hilfe und Kontakt", app["desc"],
         f'<main><div class="full">{nav()}<div class="stage"><div><h1>{name}</h1><p>{escape(app["desc"])}</p>'
         f'<a class="btn" href="{store(app)}">Im App Store ansehen</a></div>{icon(app)}</div></div>'
         f'<div class="body"><h2>Häufige Fragen</h2>{faq}<h2>Hilfe</h2><p>Etwas funktioniert nicht oder du hast eine Idee? Schreib mir an {MAIL}.</p>'
         f'<h2>Datenschutz</h2><p><a href="{urls["de"]}">Datenschutzerklärung</a><br><a href="{urls["en"]}" hreflang="en" lang="en">Privacy policy (English)</a></p></div></main>', app=app)
    for lang, title in (("de", "Datenschutz"), ("en", "Privacy policy")):
        p = data["privacy"][lang]
        shown = app["name"] if lang == "de" else app.get("name_en", app["name"])
        switch = "".join(f'<a href="{urls[l]}" hreflang="{l}" lang="{l}"{" aria-current=true" if l == lang else ""}>{t}</a>'
                         for l, t in (("de", "Deutsch"), ("en", "English")))
        short = "".join(f"<div><dt>{q}</dt><dd>{t}</dd></div>" for q, t in p["kurz"])
        page(urls[lang], f"{title}: {shown}", f"{title}: {shown}",
             f'<main><div class="full">{nav(lang)}<div class="head"><a class="from" href="/{slug}/">{icon(app)}{escape(shown)}</a>'
             f'<h1>{title}</h1><p class="lang">{switch}</p></div></div>'
             f'<div class="body"><div class="q"><dl>{short}</dl></div>{sections(p["teile"], lang, data.get("produkt", {}).get(lang, ""))}<p class="note">{p["stand"]}</p></div></main>',
             lang, app, urls)


def simple(path, title, body, index=True):
    page(path, f"{title}: Richard Schörner", title,
         f'<main><div class="full">{nav()}<div class="head"><h1>{title}</h1></div></div><div class="body">{body}</div></main>', index=index)


ready = {a["slug"] for a in APPS if (ROOT / "inhalt" / f"{a['slug']}.json").exists()}
home(ready)
for a in APPS:
    if a["slug"] in ready:
        app_pages(a, load(f"{a['slug']}.json"))
simple("/impressum/", "Impressum",
       f"<h2>Angaben gemäß § 5 DDG</h2><p>Richard Schörner<br>Wilhelmstraße 6<br>47198 Duisburg<br>Deutschland</p><h2>Kontakt</h2><p>E-Mail: {MAIL}</p>")
simple("/datenschutz/", "Datenschutz",
       "<p>Diese Erklärung gilt nur für diese Webseite. Die Erklärung zu einer App findest du auf der Seite der App.</p>"
       + sections(["verantwortlicher", ["Hosting bei GitHub",
           "<p>Die Webseite liegt bei GitHub Pages. Anbieter ist die GitHub, Inc. in den USA. Beim Aufruf verarbeitet GitHub technische Daten wie deine IP-Adresse, "
           "um die Seite auszuliefern und ihre Sicherheit zu gewährleisten. Ich selbst habe keinen Zugriff auf diese Daten. Rechtsgrundlage ist Art. 6 Abs. 1 Buchst. f DSGVO. "
           "Mein berechtigtes Interesse ist eine sichere und zuverlässige Webseite. Mehr dazu steht in der "
           '<a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" hreflang="en">Datenschutzerklärung von GitHub</a> (Englisch).</p>'],
           ["Keine Cookies, kein Tracking", "<p>Ich setze keine Cookies und nutze keine Analyse- oder Werbedienste. Schriften und Bilder werden nicht von anderen Anbietern nachgeladen.</p>"],
           "kontakt", "rechte"], "de") + '<p class="note">Stand: 1. Januar 2027</p>')
simple("/404.html", "Seite nicht gefunden", '<p>Diese Seite gibt es nicht. <a href="/">Zu allen Apps</a></p>', index=False)
