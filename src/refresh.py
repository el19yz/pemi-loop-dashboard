"""Refresh pipeline.
  python3 -I src/refresh.py known            -> prints JSON list of stored report ids (for scrape_snippet.js)
  python3 -I src/refresh.py ingest FILE      -> merge browser output (tool-result file) into raw store
  python3 -I src/refresh.py todo             -> list stored in-window reports lacking an annotation
  python3 -I src/refresh.py build            -> weather + routing + assemble -> site/data.json
Annotations live in src/annotations.py; a report annotated with route=None is excluded (not loop-relevant)."""
import json,sys,os,datetime,subprocess,urllib.request
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0,'src')
TODAY=datetime.date.today(); CUTOFF=(TODAY-datetime.timedelta(days=30)).isoformat()
def load(p,d): return json.load(open(p)) if os.path.exists(p) else d
store=load('raw/reports.json',[])

def mwn(days):
    """Measured wind at Mount Washington summit (NWS station KMWN), aggregated per local day.
    The API serves ~7 days of hourly observations, so values accumulate in raw/kmwn.json across runs."""
    from zoneinfo import ZoneInfo
    obs=load('raw/kmwn.json',{})
    try:
        r=subprocess.run(['curl','-s','-f','-m','60','--retry','3','-H','Accept: application/geo+json','-A','pemi-loop-dashboard (GitHub Actions)',
                          'https://api.weather.gov/stations/KMWN/observations?limit=500'],capture_output=True,check=True)
        kmh=lambda q: None if not q or q.get('value') is None else round(q['value']*0.621371,1)
        for f in json.loads(r.stdout)['features']:
            p=f['properties']; obs[p['timestamp']]=[kmh(p.get('windSpeed')),kmh(p.get('windGust'))]
    except Exception as e:
        print('KMWN fetch failed, using stored observations:',e)
    cut=(datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(days=45)).isoformat()
    obs={k:v for k,v in obs.items() if k>=cut}
    json.dump(obs,open('raw/kmwn.json','w'),indent=0,sort_keys=True)
    tz=ZoneInfo('America/New_York'); byday={}
    for t,(ws,wg) in obs.items():
        d=datetime.datetime.fromisoformat(t).astimezone(tz).date().isoformat(); byday.setdefault(d,([],[]))
        if ws is not None: byday[d][0].append(ws)
        if wg is not None: byday[d][1].append(wg)
    out=dict(time=[],wind=[],gust=[])
    for d in days:
        if d not in byday: continue
        ws,wg=byday[d]
        out['time'].append(d); out['wind'].append(round(sum(ws)/len(ws),1) if len(ws)>=12 else None); out['gust'].append(max(wg+ws) if wg else None)
    print('KMWN days:',len(out['time']))
    return out
cmd=sys.argv[1]
if cmd=='known':
    print(json.dumps([r['id'] for r in store]),CUTOFF)
elif cmd=='ingest':
    t=json.load(open(sys.argv[2]))
    t=t[0]['text'] if isinstance(t,list) else t
    s=t[:t.rindex('"')+1] if not t.lstrip().startswith('{') else t
    d=json.loads(json.loads(s)) if s.lstrip().startswith('"') else json.loads(s)
    ids={r['id'] for r in store}; new=[r for r in d['details'] if r['id'] not in ids]
    store+=new; json.dump(store,open('raw/reports.json','w'),indent=1)
    json.dump(d['listing'],open('raw/listing.json','w'))
    open('raw/scraped_at.txt','w').write(datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
    print('new detailed reports:',[ (r['id'],r.get('Peaks','')[:40]) for r in new])
elif cmd in ('todo','build'):
    import importlib, annotations; importlib.reload(annotations)
    import re as _re
    iso=lambda x: datetime.datetime.strptime(_re.sub(r'^\w+, ','',x.strip()),'%B %d, %Y').date().isoformat()
    inwin=[r for r in store if iso(r['Date of Hike'])>=CUTOFF]
    todo=[r['id'] for r in inwin if r['id'] not in annotations.R and r['id'] not in annotations.EXCLUDE]
    print('unannotated:',todo)
    if cmd=='build':
        if todo: print('WARNING: unannotated reports are left out of this build')
        keep=[r for r in inwin if r['id'] in annotations.R]
        json.dump(keep,open('raw/reports_f.json','w'),indent=1)
        u=('https://api.open-meteo.com/v1/forecast?latitude={}&longitude={}&elevation={}&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,rain_sum,snowfall_sum,wind_speed_10m_mean,wind_gusts_10m_max'
           '&past_days=31&forecast_days=8&timezone=America%2FNew_York&temperature_unit=fahrenheit&wind_speed_unit=mph&precipitation_unit=inch')
        W={}
        for k,(la,lo,el) in {'ridge':(44.1607,-71.6444,1600),'valley':(44.0637,-71.5887,355)}.items():
            dd=json.loads(subprocess.run(['curl','-s','-m','60','--retry','3',u.format(la,lo,el)],capture_output=True,check=True).stdout)['daily']
            W[k]=dict(time=dd['time'],tmax=dd['temperature_2m_max'],tmin=dd['temperature_2m_min'],precip=dd['precipitation_sum'],rain=dd['rain_sum'],snow=dd['snowfall_sum'],gust=dd['wind_gusts_10m_max'],wind=dd['wind_speed_10m_mean'])
        W['mwn']=mwn(W['ridge']['time'])
        json.dump(W,open('weather.json','w'))
        subprocess.run([sys.executable,'-I','src/build.py'],check=True)
        subprocess.run([sys.executable,'-I','src/assemble.py','raw/listing.json'],check=True)
        subprocess.run(['cp','data.json','site/data.json'],check=True)
        print('built site/data.json; window from',CUTOFF)
