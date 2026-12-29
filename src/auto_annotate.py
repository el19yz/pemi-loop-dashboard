"""Annotate new in-window reports automatically (hybrid: keyword rules first, Claude for the rest).

For each stored report within the 30-day window that has no manual annotation (annotations.R),
is not excluded, and has no automatic annotation yet:

1. Rules: map listed peaks and trails to route waypoints and read gear / water / snow from the
   report's own fields. Accepted only if every peak is recognised, a trailhead is found, routing
   through the trail graph succeeds, and the gear text has no negation or conflicting signals.
2. Otherwise, if ANTHROPIC_API_KEY is set: ask Claude Haiku 5.5 for the annotation as JSON
   (schema-constrained), then route it the same way. A report Claude marks as not
   loop-relevant is excluded.
3. Otherwise (no key, API error, or Claude's route fails) rough(): a lenient keyword pass that
   skips unknown peaks, guesses the trailhead, reads gear from the structured fields and falls back
   to the shortest maintained-trail path. Reports with no loop peaks are excluded. Marked 'rough'.
4. Only if even that cannot route is the report listed as pending.

Results go to raw/annotations_auto.json: {"R": {id: annotation}, "exclude": [ids], "pending": {id: reason}}.
Manual entries in annotations.py always win. Re-running retries pending reports.

    python3 -I src/auto_annotate.py [--no-llm]
"""
import datetime, json, os, re, sys

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, 'src')
import annotations
from annotations import WP
from graph import G, hav
from build import route as route_report

MODEL = 'claude-haiku-5-5'
STORE = 'raw/annotations_auto.json'
TODAY = datetime.date.today()
CUTOFF = (TODAY - datetime.timedelta(days=30)).isoformat()

# peak names as written in reports -> waypoint key (checked in order; first match wins)
PEAKS = [
    (r'\blittle haystack\b', 'LHAY'), (r'\bnorth lafayette\b|\bn\.? lafayette\b', 'N_LAF'),
    (r'\blafayette\b', 'LAFAYETTE'), (r'\btruman\b', 'TRUMAN'), (r'\blincoln\b', 'LINCOLN'),
    (r'\bliberty\b', 'LIBERTY'), (r'\bflume\b', 'FLUME'), (r'\bgarfield\b', 'GARFIELD'),
    (r'\bgalehead\b', 'GALEHEAD'), (r'\bsouth twin\b|\bs\.? twin\b', 'STWIN'),
    (r'\bnorth twin\b|\bn\.? twin\b', 'NTWIN'), (r'\bguyot\b', 'GUYOT'), (r'\bzeacliff\b', 'ZEACLIFF'),
    (r'\bzealand\b', 'ZEALAND'), (r'\bwest bond\b|\bw\.? bond\b', 'WBOND'), (r'\bbondcliff\b', 'BONDCLIFF'),
    (r'\bbond\b', 'BOND'), (r"\bowl'?s ?head\b|\bowls head\b", 'OWLS'), (r'\bhale\b', 'HALE'),
    (r'\bwhaleback\b', 'WHALEBACK'), (r'\bshoal\b', 'SHOAL'),
]
# trail (lower case, as in graph names/aliases) -> trailhead waypoint
TRAILHEADS = {
    'lincoln woods trail': 'TH_LW', 'osseo trail': 'TH_LW', 'wilderness trail': 'TH_LW',
    'liberty spring trail': 'TH_WH', 'whitehouse trail': 'TH_WH', 'flume slide trail': 'TH_WH',
    'falling waters trail': 'TH_OBP', 'old bridle path': 'TH_OBP', 'old bridal path': 'TH_OBP',
    'skookumchuck trail': 'TH_SKOOK', 'garfield trail': 'TH_GARF', 'mount garfield trail': 'TH_GARF',
    'mt. garfield trail': 'TH_GARF', 'gale river trail': 'TH_GALE', 'north twin trail': 'TH_NTWIN',
    'n twin trail': 'TH_NTWIN', 'zealand trail': 'TH_ZEAL', 'hale brook trail': 'TH_HALE',
}
NEG = re.compile(r"\b(no|not|didn'?t|did not|never|without|wasn'?t|weren'?t|don'?t|unnecessary|no need)\b[^.;!?]{0,40}"
                 r"\b(spikes?|microspikes?|crampons?|snowshoes?|traction|posthol\w*)"
                 r"|\b(spikes?|crampons?|snowshoes?|traction)\b[^.;!?]{0,30}\b(didn'?t|did not|never|not)\b"
                 r"|\b(spikes?|crampons?|snowshoes?)\b[^.;!?]{0,40}\b(useless|unnecessary|overkill)\b"
                 r"|left (our|my|the|their) (spikes?|crampons?|snowshoes?)"
                 r"|free ride|got a ride|if (you|your) prefer|optional|overkill", re.I)


def text_of(rep, *keys):
    return ' '.join(rep.get(k, '') or '' for k in keys)


ELEV = re.compile(r"\b(\d,?\d{3})\s*(?:ft|feet|foot|'|’)", re.I)
SNOWCTX = re.compile(r"spike|traction|snow|ice|icy|bare|micro|crampon|k-?10|hillsound", re.I)


def snowline(text):
    """First elevation (ft) mentioned next to a snow/ice/traction word, e.g. 'spikes went on at 2700'' -> 2700."""
    for m in ELEV.finditer(text or ''):
        ft = int(m.group(1).replace(',', ''))
        ctx = text[max(0, m.start() - 70):m.end() + 40]
        if 1500 <= ft <= 5300 and SNOWCTX.search(ctx) and not re.search(r'footers?', ctx[m.end() - max(0, m.start() - 70):][:12]):
            return ft
    return None


def first_sentences(s, n=220):
    s = re.sub(r'\s+', ' ', s or '').strip()
    if len(s) <= n:
        return s
    cut = s[:n]
    k = max(cut.rfind('. '), cut.rfind('! '), cut.rfind('? '))
    return (cut[:k + 1] if k > 60 else cut.rstrip() + '…')


def rules(rep):
    """Return (annotation, None) or (None, reason)."""
    peaks_field = re.sub(r',\s*NH\s*$', '', rep.get('Peaks', ''))
    names = [p.strip() for p in peaks_field.split(',') if p.strip()]
    keys = []
    for nm in names:
        k = next((key for pat, key in PEAKS if re.search(pat, nm, re.I)), None)
        if k is None:
            return None, f'unrecognised peak "{nm}"'
        keys.append(k)
    if not keys:
        return None, 'no peaks listed'
    trails = [t.strip().lower() for t in rep.get('Trails', '').split(',') if t.strip()]
    ths = [TRAILHEADS[t] for t in trails if t in TRAILHEADS]
    if not ths:
        return None, 'no trailhead trail listed'
    start = ths[0]
    end = next((t for t in ths if t != start), start)
    # visit peaks greedily from the start trailhead (report peak order is not reliably travel order)
    order, left, cur = [], list(dict.fromkeys(keys)), WP[start]
    while left:
        nxt = min(left, key=lambda k: hav(cur, WP[k])); order.append(nxt); left.remove(nxt); cur = WP[nxt]
    # out-and-back: draw the line once (as the manual annotations do); a loop from one trailhead
    # (two trailhead trails listed, e.g. Falling Waters + Old Bridle Path) returns to it
    loop = len({t for t in trails if t in TRAILHEADS}) > 1
    route = [start] + order + ([end] if end != start or loop else [])

    body = text_of(rep, 'Comments', 'Recommended Equipment', 'Surface Conditions', 'Water Crossing Notes')
    if NEG.search(body):
        return None, 'negated gear statement'
    eq = (rep.get('Recommended Equipment') or '').lower()
    low = body.lower()
    if 'crampon' in low:
        traction = 3
    elif re.search(r'\bk-?10|hillsound pro|aggressive|sharp(er)? spikes|full traction', low):
        traction = 2
    elif re.search(r'spike|light traction|exospike|traction', low):
        traction = 1
    elif re.search(r'bare ?boot|bare-boot', low) or eq.strip() in ('', 'none'):
        traction = 0
    else:
        return None, 'traction unclear'
    if re.search(r'snowshoe|posthol|drift|knee|thigh|waist', low):
        return None, 'snow depth needs reading'
    surf = (rep.get('Surface Conditions') or '').lower()
    deep = re.search(r'packed powder|unpacked powder|snow - (packed|unpacked)|deep', surf)
    flot = 1 if deep else 0
    wtxt = (rep.get('Water Crossing Notes') or '').strip()
    wl = wtxt.lower()
    if not wtxt or wl in ('none', 'n/a', 'na'):
        water = None
    elif re.search(r'\bwad(e|ed|ing)\b|high water|turned (back|around)|too high|knee deep|thigh', wl):
        water = 2
    elif re.search(r'\bic(y|e)\b|careful|\bwet\b|slippery|glaz', wl):
        water = 1
    elif re.search(r'rock ?hop|easy|low|no issue|fine|dry', wl):
        water = 0
    else:
        return None, 'water crossing unclear'
    return dict(route=route,
                summary=f"{peaks_field}. {first_sentences(rep.get('Comments'))}".strip(),
                traction=traction, flotation=flot, water=water, water_txt=first_sentences(wtxt, 200),
                access=first_sentences(rep.get('Parking/Access Road Notes'), 200),
                maint=first_sentences(rep.get('Trail Maintenance Notes'), 200),
                snow=(rep.get('Surface Conditions') or '')[:160],
                conf='listed', note='Automatically annotated from keywords; not reviewed.',
                trails_override=None, auto='rules', snowline_ft=snowline(rep.get('Comments'))), None



NEG_BEFORE = re.compile(r"\b(no|not|didn'?t|did not|never|without|wasn'?t|weren'?t|don'?t|unnecessary|no need|"
                        r"left (our|my|the|their)|no one|nobody|instead of)\b[^.;!?]{0,40}$", re.I)
NEG_AFTER = re.compile(r"^[^.;!?]{0,40}\b(useless|unnecessary|not (needed|necessary|required)|overkill|"
                       r"(were|was|are|is)n'?t (needed|necessary|required)|stayed (in|on)|in (the|our|my) (car|vehicle|pack)s?|"
                       r"never came out|not used)\b", re.I)
HYPO_BEFORE = re.compile(r"\b(may|might|could|would|if)\b[^.;!?]{0,25}$", re.I)
HYPO_AFTER = re.compile(r"^\w*[^.;!?\w]{1,3}(may|might|could|would)\b", re.I)


def _neg(body, word):
    """True if every mention of `word` in body is negated ('no snowshoes', 'snowshoes would have been
    useless', 'left our snowshoes in the car') or hypothetical ('crampons may work too')."""
    hits = [m for m in re.finditer(word, body, re.I)]
    if not hits:
        return False
    def off(m):
        pre, post = body[max(0, m.start() - 45):m.start()], body[m.end():m.end() + 60]
        return bool(NEG_BEFORE.search(pre) or NEG_AFTER.search(post) or HYPO_BEFORE.search(pre) or HYPO_AFTER.search(post))
    return all(off(m) for m in hits)


def order_peaks(start, keys, end=None):
    """Visit order minimising straight-line distance from start (to end, if given): greedy + 2-opt."""
    order, left, cur = [], list(keys), WP[start]
    while left:
        nxt = min(left, key=lambda k: hav(cur, WP[k])); order.append(nxt); left.remove(nxt); cur = WP[nxt]
    pts = [start] + order + ([end] if end else [])
    length = lambda q: sum(hav(WP[a], WP[b]) for a, b in zip(q, q[1:]))
    improved = True
    while improved:
        improved = False
        for i in range(1, len(order) + 1):
            for j in range(i + 1, len(order) + 1):
                q = pts[:i] + pts[i:j + 1][::-1] + pts[j + 1:]
                if length(q) < length(pts) - 1e-6:
                    pts, improved = q, True
        order = pts[1:len(order) + 1]
    return order


def rough(rep, g):
    """Lenient fallback used when the strict rules decline and no Claude API is available.

    Returns (annotation, None), ('exclude', reason) or (None, reason). Peaks that are not
    recognised are skipped; a missing trailhead becomes the one nearest the first peak; gear,
    snow and water are read mainly from the report's structured fields; if the listed trails
    do not route, the shortest path over maintained trails is used. Marked conf='rough'.
    """
    peaks_field = re.sub(r',\s*NH\s*$', '', rep.get('Peaks', ''))
    names = [p.strip() for p in peaks_field.split(',') if p.strip()]
    keys = list(dict.fromkeys(k for nm in names
                              for k in [next((key for pat, key in PEAKS if re.search(pat, nm, re.I)), None)] if k))
    if not keys:
        return 'exclude', 'no Pemi Loop peaks listed'
    trails = [t.strip().lower() for t in rep.get('Trails', '').split(',') if t.strip()]
    ths = list(dict.fromkeys(TRAILHEADS[t] for t in trails if t in TRAILHEADS))
    if not ths:
        ths = [min((k for k in WP if k.startswith('TH_')), key=lambda k: hav(WP[k], WP[keys[0]]))]
    start = ths[0]
    loop = len({t for t in trails if t in TRAILHEADS}) > 1   # e.g. Falling Waters + Old Bridle Path
    end = ths[1] if len(ths) > 1 else (start if loop else None)
    route = [start] + order_peaks(start, keys, end) + ([end] if end else [])

    eq = (rep.get('Recommended Equipment') or '').lower()
    surf = (rep.get('Surface Conditions') or '').lower()
    body = text_of(rep, 'Comments', 'Recommended Equipment', 'Water Crossing Notes')
    low = body.lower()
    if 'crampon' in low and not _neg(body, 'crampon'):
        traction = 3
    elif re.search(r'\bk-?10|hillsound pro|sharp(er)? spikes|full traction', low) or re.search(r'(^|, )traction\b', eq):
        traction = 2
    elif 'light traction' in eq or (re.search(r'spike', low) and not _neg(body, r'spike')):
        traction = 1
    elif re.search(r'bare ?-?boot', low) or eq.strip() == 'none':
        traction = 0
    else:
        traction = None   # not stated
    if re.search(r'snowshoes? (were |are )?(needed|required|essential|mandatory|a must)|must have snowshoes', low):
        flot = 3
    elif 'snowshoe' in eq or not _neg(body, 'snowshoe') and 'snowshoe' in low:
        flot = 2
    elif re.search(r'drift|posthol', surf + ' ' + low):
        flot = 1
    else:
        flot = 0
    wtxt = (rep.get('Water Crossing Notes') or '').strip()
    wl = wtxt.lower()
    if not wtxt or wl in ('none', 'n/a', 'na'):
        water = None
    elif re.search(r'\bwad(e|ed|ing)\b|high water|turned (back|around)|too high|knee deep|thigh', wl):
        water = 2
    elif re.search(r'\bic(y|e)\b|careful|\bwet\b|slippery|glaz', wl):
        water = 1
    elif re.search(r'rock ?hop|easy|low|no issue|fine|dry', wl):
        water = 0
    else:
        water = None
    a = dict(route=route,
             summary=f"{peaks_field}. {first_sentences(rep.get('Comments'))}".strip(),
             traction=traction, flotation=flot, water=water, water_txt=first_sentences(wtxt, 200),
             access=first_sentences(rep.get('Parking/Access Road Notes'), 200),
             maint=first_sentences(rep.get('Trail Maintenance Notes'), 200),
             snow=(rep.get('Surface Conditions') or '')[:160],
             conf='rough', note='Rough automatic placement from keywords (no AI); route and gear not reviewed.',
             trails_override=None, auto='rough', snowline_ft=snowline(rep.get('Comments')))
    # listed trails first, then any maintained trail, then drop waypoints that still will not route
    for allow_all, drops in ((False, 0), (True, 0), (True, 4)):
        a['allow_all'], a['route'] = allow_all, route[:]
        for _ in range(drops + 1):
            lines, _, probs = route_report(rep, a, g)
            if lines and not probs:
                if not allow_all:
                    a.pop('allow_all')
                return a, None
            bad = {w for p in probs for w in p[1].split('->')} - {a['route'][0]}
            if len(a['route']) - len(bad) < 2:
                break
            a['route'] = [w for w in a['route'] if w not in bad]
    return None, 'could not fit the route to the trail graph'


SYSTEM = """You annotate hiking trip reports for a Pemigewasset Loop (White Mountains, NH) conditions dashboard.
Read the report and return the annotation JSON. Rules:
- relevant: false only if the hike does not touch the Pemi Loop area (Franconia Ridge, Garfield, Galehead, the Twins, Guyot, Bonds, Owl's Head, Zealand, Lincoln Woods, Osseo).
- route: ordered waypoint keys from the list given, starting at a trailhead key (TH_*) and ending at the exit trailhead for traverses/loops. Include every summit reached, huts/tentsites only when they disambiguate the path. Out-and-back hikes return to the same trailhead. If a turnaround point is between waypoints, end at the nearest waypoint and say so in note.
- traction: 0 bare boots OK, 1 light (microspikes / rock spikes / Exospikes), 2 sharp/aggressive spikes (K10, Hillsound Pro) strongly advised, 3 crampons used or advised.
- flotation: 0 no snow issue, 1 drifts present but snowshoes not needed, 2 snowshoes would have helped, 3 snowshoes needed (postholing, turned back); null if not stated.
- water: 0 easy, 1 icy rocks / care needed, 2 wade or high water / turned back; null if not stated.
- summary: 1-2 sentences, factual, about conditions and gear, in your own words. water_txt, access, maint, snow: short factual notes from the report, empty string if none.
- conf: "listed" if the route follows directly from the listed peaks and trails, "inferred" if you had to guess direction, exit, or a bushwhack.
- Read negations carefully ("didn't need snowshoes" means flotation 0 or 1, not 3).
- snowline_ft: the elevation in feet where the report says snow/ice began or traction went on (on the ascent); null if no elevation is stated."""


def schema():
    keys = sorted(WP)
    nullable_int = lambda vals: {'anyOf': [{'type': 'integer', 'enum': vals}, {'type': 'null'}]}
    props = {
        'relevant': {'type': 'boolean'},
        'route': {'type': 'array', 'items': {'type': 'string', 'enum': keys}},
        'summary': {'type': 'string'}, 'traction': {'type': 'integer', 'enum': [0, 1, 2, 3]},
        'flotation': nullable_int([0, 1, 2, 3]), 'water': nullable_int([0, 1, 2]),
        'water_txt': {'type': 'string'}, 'access': {'type': 'string'}, 'maint': {'type': 'string'},
        'snow': {'type': 'string'}, 'conf': {'type': 'string', 'enum': ['listed', 'inferred']},
        'note': {'type': 'string'},
        'snowline_ft': {'anyOf': [{'type': 'integer'}, {'type': 'null'}]},
    }
    return {'type': 'object', 'properties': props, 'required': list(props), 'additionalProperties': False}


def llm(client, rep):
    import anthropic
    wp = '\n'.join(f'{k}: {v[0]:.4f},{v[1]:.4f}' for k, v in sorted(WP.items()))
    fields = {k: v for k, v in rep.items() if k not in ('id', 'Name', 'Dog-Related Notes', 'Bugs', 'Lost and Found')}
    msg = (f'Waypoint keys (lat,lon). TH_* are trailheads; TH_WH = Whitehouse/Basin (Liberty Spring), TH_OBP = '
           f'Old Bridle Path/Falling Waters lot, TH_LW = Lincoln Woods.\n{wp}\n\nReport:\n{json.dumps(fields, indent=1)}')
    try:
        r = client.messages.create(
            model=MODEL, max_tokens=4000, system=SYSTEM,
            messages=[{'role': 'user', 'content': msg}],
            output_config={'effort': 'medium', 'format': {'type': 'json_schema', 'schema': schema()}},
        )
    except anthropic.APIConnectionError as e:
        return None, f'API connection error: {e}'
    except anthropic.APIStatusError as e:
        print('Claude API error', e.status_code, getattr(e, 'message', str(e))[:500])
        if 'credit balance' in str(getattr(e, 'message', '')):
            return None, 'Claude API account is out of credits'
        return None, f'API error {e.status_code}'
    if r.stop_reason == 'refusal':
        return None, 'model declined'
    if r.stop_reason == 'max_tokens':
        return None, 'model output cut off'
    try:
        a = json.loads(next(b.text for b in r.content if b.type == 'text'))
    except (StopIteration, json.JSONDecodeError):
        return None, 'unparseable model output'
    if not a.pop('relevant'):
        return 'exclude', None
    r_ = a['route']
    if len(r_) < 2 or not r_[0].startswith('TH_'):
        return None, 'model route lacks a trailhead'
    if len(r_) > 2 and r_[-1] == r_[0]:
        r_.pop()   # out-and-back: draw once
    a.update(trails_override=None, auto=MODEL,
             note=(a['note'] + ' ' if a['note'] else '') + 'Annotated by Claude Haiku; not reviewed.')
    return a, None


def main():
    use_llm = '--no-llm' not in sys.argv and os.environ.get('ANTHROPIC_API_KEY')
    client = None
    if use_llm:
        import anthropic
        client = anthropic.Anthropic()
    store = json.load(open(STORE)) if os.path.exists(STORE) else {'R': {}, 'exclude': [], 'pending': {}}
    reports = json.load(open('raw/reports.json'))
    g = G(json.load(open('raw/osm.json'))['ways'])
    iso = lambda x: datetime.datetime.strptime(re.sub(r'^\w+, ', '', x.strip()), '%B %d, %Y').date().isoformat()
    done = set(annotations.R_MANUAL) | set(annotations.EXCLUDE_MANUAL) | set(store['R']) | set(store['exclude'])
    todo = [r for r in reports if iso(r['Date of Hike']) >= CUTOFF and r['id'] not in done]
    store['pending'] = {k: v for k, v in store['pending'].items() if k not in done}
    for rep in todo:
        rid = rep['id']
        a, why = rules(rep)
        if a:
            lines, _, probs = route_report(rep, a, g)
            if probs or not lines:
                a, why = None, 'rules route did not fit the trail graph'
        if a is None and client is not None:
            a, why2 = llm(client, rep)
            if a == 'exclude':
                store['exclude'].append(rid); store['pending'].pop(rid, None)
                print(rid, 'excluded (not loop-relevant, per Claude)'); continue
            if a:
                lines, _, probs = route_report(rep, a, g)
                if probs or not lines:
                    a, why2 = None, 'Claude route did not fit the trail graph: ' + '; '.join(p[2] for p in probs[:3])
            why = why2 or why
        if a is None:
            r2, why3 = rough(rep, g)
            if r2 == 'exclude':
                store['exclude'].append(rid); store['pending'].pop(rid, None)
                print(rid, 'excluded:', why3); continue
            a, why = r2, (why3 or why)
        if a:
            store['R'][rid] = a; store['pending'].pop(rid, None)
            print(rid, 'annotated by', a['auto'], a['route'])
        else:
            store['pending'][rid] = why
            print(rid, 'pending:', store['pending'][rid])
    # drop entries that have aged out of the window
    inwin = {r['id'] for r in reports if iso(r['Date of Hike']) >= CUTOFF}
    store['R'] = {k: v for k, v in store['R'].items() if k in inwin}
    store['pending'] = {k: v for k, v in store['pending'].items() if k in inwin}
    store['exclude'] = sorted(set(store['exclude']) & inwin)
    json.dump(store, open(STORE, 'w'), indent=1)


if __name__ == '__main__':
    main()
