#!/usr/bin/env python3
"""Generates index.html from itinerary.json. Run: python3 build.py"""
import json, re, html, datetime as dt
from pathlib import Path
root = Path(__file__).parent
d = json.loads((root/'itinerary.json').read_text())
start = dt.date.fromisoformat(d['travelStartDate']); end = dt.date.fromisoformat(d['travelEndDate'])
ndays = (end-start).days+1
esc = html.escape
ICON = {'Flight':'✈️','Transportation':'🚐','Hotel':'🏨','Tour':'🌿'}

def clean_voucher(v):
    v = re.sub(r'(<li[^>]*>[^<\[]*?)\s*\[[^\]]*\]', r'\1', v)  # drop passport/ID numbers
    assert not re.search(r'<script|\son\w+\s*=|javascript:', v, re.I)
    v = v.replace("/graphics/logo-ptw-voucher.png", "assets/logo-ptw-voucher.png")
    # remove bank account numbers (not needed by traveller)
    v = re.sub(r'<strong>Paid</strong><br>', '<strong>Paid</strong><br>', v)
    # linkify bare URLs (waivers etc.)
    v = re.sub(r'(?<![="\'>])(https?://[^\s<]+)', r'<a href="\1" target="_blank" rel="noopener noreferrer">\1</a>', v)
    # strip bootstrap-only inline wrappers
    v = v.replace("<h1>Voucher - ", "<h1 class='vtitle'>Voucher – ")
    return v

by_day = {i:[] for i in range(-1,ndays)}
for f in json.loads((root/'flights.json').read_text()):
    by_day[(dt.date.fromisoformat(f['date'])-start).days].append(dict(f,type='Flight',voucher=None))
for m in d['markers']:
    by_day[(dt.date.fromisoformat(m['date'])-start).days].append(m)
# hotel stays
stays = {}
for m in d['markers']:
    if m['type']=='Hotel':
        info = dict(m['info']); n = int(info['Number of Nights']); s=(dt.date.fromisoformat(m['date'])-start).days
        for k in range(s+1, s+n): stays[k]=m['title']

nav=[]; secs=[]
for i in range(-1,ndays):
    day = start+dt.timedelta(days=i)
    items = sorted(by_day[i], key=lambda m:m['time'])
    nav.append(f'<a href="#day{i+1}" data-date="{day.isoformat()}" data-i="{i+1}"><b>{"Day %d"%(i+1) if i>=0 else "Fly ✈"}</b><span>{day.strftime("%a %b")} {day.day}</span></a>')
    cards=[]
    if i in stays:
        cards.append(f'<div class="stay">🏨 Staying at <b>{esc(stays[i])}</b></div>')
    for m in items:
        rows=''.join(f'<div class="kv"><dt>{esc(k)}</dt><dd>{v if (isinstance(v,str) and v.startswith("<")) else esc(str(v))}</dd></div>' for k,v in m['info'] if k not in ('Hotel','Activity','Transfer') or m['type']=='Transportation' and k=='Transfer' and False)
        vhtml = ('<details><summary>View voucher</summary><div class="voucher">'+clean_voucher(m['voucher'])+'</div></details>') if m['voucher'] else ''
        cards.append(f'''<article class="card t-{m["type"].lower()}">
<header><span class="ic">{ICON.get(m["type"],"•")}</span><div><div class="meta">{esc(m["type"])} · {esc(m["time"])}</div><h3>{esc(m["title"])}</h3></div></header>
<dl>{rows}</dl>
{vhtml}
</article>''')
    if not items:
        label = 'No bookings — free day'
        cards.append(f'<div class="free">{label}</div>')
    secs.append(f'<section id="day{i+1}"><h2><small>{"Day %d"%(i+1) if i>=0 else "Travel day"}</small> {day.strftime("%A, %B")} {day.day}</h2>{"".join(cards)}</section>')

contact = d['companyContact']
page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="robots" content="noindex,nofollow">
<meta name="theme-color" content="#0f766e">
<title>TAT KUL Costa Rica Trip</title>
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="assets/icon.svg"><link rel="icon" href="assets/icon.svg">
<link rel="stylesheet" href="style.css">
</head><body>
<header id="top"><div class="title"><h1>🇨🇷 TAT KUL Costa Rica Trip!</h1><p>{(start-dt.timedelta(days=1)).strftime("%b")} {(start-dt.timedelta(days=1)).day} – {end.strftime("%b")} {end.day}, {end.year} · 8 travelers</p></div>
<nav id="nav" aria-label="Days">{"".join(nav)}</nav></header>
<main>{"".join(secs)}
<section id="contact"><h2>Pacific Trade Winds contact</h2><div class="voucher">{contact}</div></section>
</main>
<script src="app.js"></script>
</body></html>'''
(root/'index.html').write_text(page)
print('built', ndays, 'days')
