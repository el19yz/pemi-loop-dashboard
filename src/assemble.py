import json,sys,re,datetime
sys.path.insert(0,'src')
from graph import hav
from annotations import WP
listing=json.load(open(sys.argv[1]))
TODAY=datetime.date.today(); CUT=(TODAY-datetime.timedelta(days=30)).isoformat()
peaks=json.load(open('raw/recent_and_peaks.json'))['peaks']
loop=json.load(open('loop.json'))
reps=json.load(open('reports_annot.json'))
osm=json.load(open('raw/osm.json'))
looppts=[tuple(p) for s in loop for p in s['c']]
# --- dates
def pdate(s):
    m=re.match(r'(?:\w+, )?(\w{3})\w*\.? (\d+)(?:, (\d{4}))?',s)
    mon=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'].index(m.group(1))+1
    y=int(m.group(3)) if m.group(3) else (TODAY.year if mon<=TODAY.month else TODAY.year-1)
    return datetime.date(y,mon,int(m.group(2))).isoformat()
# --- context reports within 10 km
def norm(n):
    n=n.lower().replace('mts.','mount').replace('mt.','mount').replace('mt ','mount ').replace("’","'")
    n=re.sub(r'\(.*?\)','',n); n=re.sub(r'\bmountain\b','',n); n=re.sub(r'\bmount\b','',n)
    return re.sub(r'[^a-z ]','',n).strip()
P={}
for n,la,lo in peaks:
    k=norm(n); d=min(hav((la,lo),q) for q in looppts[::20])
    if k not in P or d<P[k][2]: P[k]=(la,lo,d)
detailed={r['id'] for r in reps}
ctx=[]
for id,title,dc,surf in listing:
    date=pdate(dc)
    if date<CUT or id in detailed: continue
    names=[x.strip() for x in re.split(r',| and ',title.split('via')[0]) if x.strip() and '...' not in x]
    best=None
    for nm in names:
        k=norm(nm)
        if k in P:
            d=min(hav(P[k][:2],q) for q in looppts[::4])/1000
            if best is None or d<best[0]: best=(d,P[k][0],P[k][1],nm)
    if best and best[0]<=10:
        author=re.sub(r'^(?:\w+, )?\w+\. \d+(?:, \d{4})?','',dc)
        ctx.append(dict(id=id,title=title.replace('via',' via ',1),date=date,surface=surf,km=round(best[0],1),lat=best[1],lon=best[2],
                        url='https://www.newenglandtrailconditions.com/nh/viewreport.php?entryid='+id))
print('context',len(ctx))
# --- segment coverage
names={'TH_LW':'Lincoln Woods TH','FLUME':'Flume','LIBERTY':'Liberty','LHAY':'Little Haystack','LINCOLN':'Lincoln','LAFAYETTE':'Lafayette',
 'GARFIELD':'Garfield','GALE_HUT':'Galehead Hut','STWIN':'South Twin','GUYOT':'Guyot','BOND':'Bond','BONDCLIFF':'Bondcliff'}
def grid(pts):
    g={}
    for p in pts: g.setdefault((round(p[0],3),round(p[1],3)),[]).append(p)
    return g
for r in reps:
    pts=[tuple(p) for l in r['lines'] for p in l]; G=grid(pts); r['_g']=G
    r['touches']=[w for w in ['FLUME','LIBERTY','LHAY','LINCOLN','LAFAYETTE','GARFIELD','GALE_HUT','STWIN','GUYOT','BOND','BONDCLIFF'] if any(hav(p,WP[w])<120 for p in pts)]
def near(G,p,tol=60):
    k=(round(p[0],3),round(p[1],3))
    for dx in (-.001,0,.001):
        for dy in (-.001,0,.001):
            for q in G.get((round(k[0]+dx,3),round(k[1]+dy,3)),[]):
                if hav(p,q)<tol: return True
    return False
for i,s in enumerate(loop):
    s['id']=i; s['name']=f"{names[s['frm']]} → {names[s['to']]}"
    cov=[]
    for r in reps:
        f=sum(near(r['_g'],tuple(p)) for p in s['c'])/len(s['c'])
        if f>=0.3: cov.append(r['id'])
    s['reports']=cov
    s['_frac']={r['id']:sum(near(r['_g'],tuple(p)) for p in s['c'])/len(s['c']) for r in reps}
    print(s['name'],len(cov))
# partial: only for reports that cover no full section; attach to the section(s) they actually overlap,
# else to the sections ending at the loop peak they reach (no double counting with full coverage)
full_ids={i for s in loop for i in s['reports']}
for s in loop: s['partial']=[]
for r in reps:
    if r['id'] in full_ids: continue
    over=[s for s in loop if s['_frac'][r['id']]>0]
    if over:
        best=max(over,key=lambda s:s['_frac'][r['id']]); best['partial'].append(r['id'])
    else:
        for s in loop:
            if s['frm'] in r['touches'] or s['to'] in r['touches']: s['partial'].append(r['id'])
for s in loop: del s['_frac']
for r in reps:
    del r['_g']
    r['segments']=[s['id'] for s in loop if r['id'] in s['reports']]
    pts=[tuple(p) for l in r['lines'] for p in l]
    r['touches']=[w for w in ['FLUME','LIBERTY','LHAY','LINCOLN','LAFAYETTE','GARFIELD','GALE_HUT','STWIN','GUYOT','BOND','BONDCLIFF'] if any(hav(p,WP[w])<120 for p in pts)]
    r['cat']='section' if r['segments'] else ('peak' if r['touches'] else 'adjacent')
    r['onloop']=r['cat']!='adjacent'
def pip(pt,poly):
    x,y=pt[1],pt[0]; inside=False
    for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
        xi,yi,xj,yj=b,a,d,c
        if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi: inside=not inside
    return inside
extra_ct=json.load(open('caltopo_extra.json'))
for r in reps:
    pts=[p for l in r['lines'] for p in l][::2]
    r['slow']=[pg['t'] for pg in extra_ct['polys'] if any(pip(p,pg['c']) for p in pts)]
# background trails
bg=[dict(n=w['n'],c=w['c'][::2]+[w['c'][-1]]) for w in osm['ways']]
peaksel=[p for p in osm['pts'] if p['k']=='peak' and p.get('n')]
extra=[{'n':'West Bond','lat':44.1543,'lon':-71.5440},{'n':'Zealand Mountain','lat':44.1795,'lon':-71.5215},{'n':'Mount Truman','lat':44.1543,'lon':-71.6455},{'n':'North Lafayette','lat':44.1680,'lon':-71.6430}]
pk=[{'n':p['n'],'lat':p['lat'],'lon':p['lon'],'ele':p.get('ele')} for p in peaksel]+extra
water=[
 dict(n='Liberty Spring',lat=44.1171,lon=-71.6468,kind='spring',status='unsure',note='No report in window mentions the spring itself (only the stream crossing on Liberty Spring Trail).'),
 dict(n='Garfield Ridge Shelter spring',lat=44.1908,lon=-71.6083,kind='spring',status='unsure',note='Not mentioned. Reports describe the iced waterfall on Garfield Ridge Trail nearby (running water, not a confirmed drinking source).'),
 dict(n='Galehead Hut',lat=44.1881,lon=-71.5689,kind='hut',status='unsure',note='No report confirms hut status or water in window.'),
 dict(n='Guyot Shelter spring',lat=44.1610,lon=-71.5352,kind='spring',status='unsure',note='Not mentioned. One report (Nov 17) planned an overnight at Guyot Shelter but gave no water info.'),
 dict(n='Thirteen Falls tentsite / Franconia Brook',lat=44.1652,lon=-71.5949,kind='stream',status='unsure',note='Off the standard loop; not mentioned.'),
 dict(n='Zealand Falls Hut',lat=44.1958,lon=-71.4944,kind='hut',status='staffed (Dec 6)',note='Report 83911 (Dec 6): "said hi to the lone caretaker". Water availability not stated.'),
 dict(n='Greenleaf Hut',lat=44.1604,lon=-71.6604,kind='hut',status='unsure',note='Not on the loop; no status reported.'),
]
wx=json.load(open('weather.json'))
import os
scraped=open('raw/scraped_at.txt').read().strip() if os.path.exists('raw/scraped_at.txt') else None
from annotations import PENDING
_store={r['id']:r for r in json.load(open('raw/reports.json'))}
pending=[dict(id=k,reason=v,peaks=_store[k].get('Peaks','').replace(', NH',''),date=pdate(_store[k]['Date of Hike']),
              url='https://www.newenglandtrailconditions.com/nh/viewreport.php?entryid='+k) for k,v in PENDING.items() if k in _store]
# trailheads: (key, label, trails served, label direction on the map; None = hover only)
TH=[('TH_LW','Lincoln Woods TH','Lincoln Woods Trail, Osseo Trail (Kancamagus Hwy)','right'),
    ('TH_WH','Whitehouse TH','Liberty Spring Trail, Flume Slide Trail via Whitehouse Trail / bike path','left'),
    ('TH_BASIN','The Basin','Franconia Notch bike path to Liberty Spring Trail',None),
    ('TH_OBP','Lafayette Place TH','Old Bridle Path, Falling Waters Trail','left'),
    ('TH_SKOOK','Skookumchuck TH','Skookumchuck Trail (Rt 3)','left'),
    ('TH_GARF','Garfield Trail TH','Garfield Trail (Gale River Rd)','left'),
    ('TH_GALE','Gale River TH','Gale River Trail','top'),
    ('TH_NTWIN','North Twin TH','North Twin Trail (Haystack Rd)','right'),
    ('TH_ZEAL','Zealand Trail TH','Zealand Trail (Zealand Rd)','right'),
    ('TH_HALE','Hale Brook TH','Hale Brook Trail (Zealand Rd)','left')]
trailheads=[dict(n=n,trails=t,dir=d,lat=WP[k][0],lon=WP[k][1]) for k,n,t,d in TH]
data=dict(trailheads=trailheads,pending=pending,scraped_at=scraped,caltopo=extra_ct,generated=TODAY.isoformat(),window=[CUT,max((r['date'] for r in reps),default=CUT)],loop=loop,reports=reps,context=ctx,bg=bg,peaks=pk,water=water,weather=wx)
s=json.dumps(data,separators=(',',':'),ensure_ascii=False).replace('<','\\u003c')
open('data.json','w').write(s); print(len(s)//1024,'KB')
