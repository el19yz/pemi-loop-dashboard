"""Refresh raw/listing.json (the report index) from newenglandtrailconditions.com without a browser.

Writes the same format scrape_snippet.js produces: [[id, title, date_cell, surface], ...],
restricted to hikes on or after the 30-day cutoff. Only the listing is fetched; detailed
reports still need scrape_snippet.js + a hand annotation in annotations.py.

    python3 -I src/scrape_listing.py
"""
import datetime, html, json, os, re, sys, time, urllib.request

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = 'https://www.newenglandtrailconditions.com/nh/index.php?limit1={}&limit2={}'
UA = 'Mozilla/5.0 (compatible; pemi-loop-dashboard; +https://github.com/)'
TODAY = datetime.date.today()
CUTOFF = (TODAY - datetime.timedelta(days=30)).isoformat()
MON = dict(Jan=1, Feb=2, Mar=3, Apr=4, May=5, Jun=6, Jul=7, Aug=8, Sep=9, Oct=10, Nov=11, Dec=12)
ROW = re.compile(r'<tr><td><A HREF="viewreport\.php\?entryid=(\d+)">.*?</tr>', re.S | re.I)
TD = re.compile(r'<td[^>]*>(.*?)</td>', re.S | re.I)


def text(cell):
    # innerText of the cell with line breaks dropped, matching what is already stored
    return html.unescape(re.sub(r'<[^>]+>', '', cell)).replace('\xa0', ' ').strip()


def iso(dcell):
    m = re.search(r'(\w{3})\w*\.? (\d+)(?:, (\d{4}))?', dcell)
    if not m or m.group(1) not in MON:
        return None
    mo = MON[m.group(1)]
    y = int(m.group(3)) if m.group(3) else (TODAY.year if mo <= TODAY.month else TODAY.year - 1)
    return datetime.date(y, mo, int(m.group(2))).isoformat()


def page(l1):
    req = urllib.request.Request(BASE.format(l1, l1 + 50), headers={'User-Agent': UA})
    for attempt in range(3):
        try:
            h = urllib.request.urlopen(req, timeout=60).read().decode('latin-1')
            break
        except OSError:
            if attempt == 2:
                raise
            time.sleep(10 * (attempt + 1))
    rows = []
    for m in ROW.finditer(h):
        c = [text(x) for x in TD.findall(m.group(0))]
        if len(c) >= 4:
            rows.append(dict(id=m.group(1), title=c[1], dcell=c[2], surf=c[3], date=iso(c[2])))
    return rows


listing = []
for i in range(0, 1000, 50):
    p = page(i)
    if not p:
        break
    listing += p
    if all(r['date'] and r['date'] < CUTOFF for r in p):
        break
    time.sleep(1)
seen, out = set(), []
for r in listing:
    if r['id'] in seen or not r['date'] or r['date'] < CUTOFF:
        continue
    seen.add(r['id'])
    out.append([r['id'], r['title'], r['dcell'], r['surf']])
if not out:
    sys.exit('scrape_listing: no rows parsed; leaving raw/listing.json unchanged')
json.dump(out, open('raw/listing.json', 'w'))
open('raw/listing_at.txt', 'w').write(datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
print('listing rows:', len(out), 'cutoff', CUTOFF)
