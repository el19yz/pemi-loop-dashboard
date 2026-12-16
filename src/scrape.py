"""Scrape newenglandtrailconditions.com without a browser (Python port of scrape_snippet.js).

1. Report index -> raw/listing.json  [[id, title, date_cell, surface], ...], hikes within 30 days.
2. Full text of new loop-area reports (same title filter as scrape_snippet.js) -> appended to
   raw/reports.json; E-Mail is dropped. Then raw/scraped_at.txt is stamped.

    python3 -I src/scrape.py
"""
import datetime, html, json, os, re, sys, time, urllib.request

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROOT = 'https://www.newenglandtrailconditions.com/nh/'
BASE = ROOT + 'index.php?limit1={}&limit2={}'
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


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    for attempt in range(3):
        try:
            raw = urllib.request.urlopen(req, timeout=60).read()
            try:
                h = raw.decode('utf-8')
            except UnicodeDecodeError:
                h = raw.decode('cp1252', errors='replace')
            break
        except OSError:
            if attempt == 2:
                raise
            time.sleep(10 * (attempt + 1))
    return h


def page(l1):
    h = get(BASE.format(l1, l1 + 50))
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
print('listing rows:', len(out), 'cutoff', CUTOFF)

# ---- detailed reports (filters copied from scrape_snippet.js)
INC = re.compile(r'Flume|Liberty|Lincoln|Lafayette|Garfield|Galehead|Twin|Bond|Owl|Zealand|Guyot|Franconia|Osseo|Wilderness|'
                 r'Thirteen|Pemi|Haystack|Truman|Whaleback|Shoal|Skookumchuck|Gale River', re.I)
EXC = re.compile(r'Hancock|Carrigain|Chocorua|Kearsarge|Cannon|Pemigewasset Trail|Smith Pond|Tremont|Avalon|Kedron|'
                 r'Haystack Mountain \(|Lincoln Trail')
LABELS = ['Peaks', 'Trails', 'Date of Hike', 'Parking/Access Road Notes', 'Surface Conditions', 'Recommended Equipment',
          'Water Crossing Notes', 'Trail Maintenance Notes', 'Dog-Related Notes', 'Bugs', 'Lost and Found', 'Comments', 'Name']
CELLS = re.compile(r'<td[^>]*>(.*?)</td>\s*<td[^>]*bgcolor=["\']?#F5F5F5["\']?[^>]*>(.*?)</td>', re.S | re.I)


def cell(x):
    x = re.sub(r'<!--.*?-->', '', x, flags=re.S)
    x = re.sub(r'\s+', ' ', x)                       # source newlines are just whitespace
    x = re.sub(r'<br\s*/?>', '\n', x, flags=re.I)
    return re.sub(r' *\n *', '\n', text(x)).strip()


def report(rid):
    h = get(ROOT + 'viewreport.php?entryid=' + rid)
    h = re.sub(r'<script.*?</script>', '', h, flags=re.S | re.I)
    o = {'id': rid}
    for row in re.split(r'<tr[\s>]', h, flags=re.I):
        m = CELLS.search(row)
        if not m:
            continue
        label = text(m.group(1)).rstrip(':').strip()
        if label == 'Date Submitted':
            d = re.search(r'\d{4}-\d{2}-\d{2}', cell(m.group(2)))
            o['submitted'] = d and d.group(0)
        elif label in LABELS:   # E-Mail, Link etc. are not kept
            o[label] = cell(m.group(2))
    return o


store = json.load(open('raw/reports.json')) if os.path.exists('raw/reports.json') else []
known = {r['id'] for r in store}
cand = [r for r in out if INC.search(r[1]) and not EXC.search(r[1]) and r[0] not in known]
new = []
for rid, *_ in cand:
    try:
        o = report(rid)
    except OSError as e:
        print('failed', rid, e)
        continue
    if 'Peaks' in o and 'Date of Hike' in o:
        new.append(o)
    else:
        print('unparsed report', rid)
    time.sleep(1)
store += new
json.dump(store, open('raw/reports.json', 'w'), indent=1)
open('raw/scraped_at.txt', 'w').write(datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
print('new detailed reports:', [(r['id'], r.get('Peaks', '')[:40]) for r in new])
