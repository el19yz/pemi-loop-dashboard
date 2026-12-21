import json, sys, re, datetime
sys.path.insert(0, 'src')
from graph import G, hav
from annotations import R, WP


def iso(s):
    return datetime.datetime.strptime(re.sub(r'^\w+, ','',s.strip()),'%B %d, %Y').date().isoformat()

def route(rep, a, g, verbose=False):
    """Route one report through the trail graph. Returns (lines, metres, problems)."""
    problems=[]
    trails=[t for t in re.split(r',',rep.get('Trails','')) if t.strip()]
    allowed=g.resolve(trails)
    if any('bike' in t.lower() for t in trails) or a['route'][0] in ('TH_BASIN',): allowed.add('Franconia Notch Bike Path')
    if '83747' == rep['id']: allowed.add('Old Osseo Trail (abandoned)')
    if rep['id'] in ('83955','83755','84095','84017'): allowed |= {'Brutus Bushwhack','Black Pond Bushwhack','Black Pond Trail','Lincoln Brook Trail','Franconia Brook Trail','Owls Head Path','Lincoln Woods Trail'}
    if rep['id']=='83770': allowed |= {'Ethan Pond Trail','Thoreau Falls Trail','Thoreau Falls Trail (Bridge Removed 2019)'}
    if rep['id'] in ('83852',): allowed |= {'Twinway','Zealand Trail','Lend-a-Hand Trail','Hale Brook Trail'}
    if rep['id'] in ('83843','83639','83948','84061'): allowed |= {'Old Bridle Path','Greenleaf Trail','Franconia Ridge Trail'}
    if rep['id']=='83740': allowed |= {'Skookumchuck Trail','Garfield Ridge Trail'}
    if rep['id'] in ('83815','83743'): allowed.add('North Twin Spur')
    if rep['id'] in ('83735','83871'): allowed |= {'Lincoln Woods Trail','East Side Road','Wilderness Trail'}
    if rep['id']=='83858': allowed |= {'Gale River Trail'}
    if rep['id']=='84044': allowed |= {'Hale Brook Trail','Lend-a-Hand Trail','Zealand Trail','Twinway','Mt Zealand path','West Bond Spur','Bondcliff Trail','Wilderness Trail','Lincoln Woods Trail','Zeacliff Pond Trail'}
    if 'North Twin Trail' in allowed: allowed.add('North Twin Spur')
    if 'Gale River Trail' in allowed: allowed.add('Garfield Ridge Trail')
    if allowed & {'East Side Trail','Bondcliff Trail','Lincoln Woods Trail'} and a['route'][0]=='TH_LW' or a['route'][-1]=='TH_LW':
        allowed |= {'Lincoln Woods Trail','East Side Road','East Side Trail','Wilderness Trail'}
    if a.get('allow_all'):  # rough auto-annotation: trail names unreadable, take shortest maintained-trail path
        allowed |= {n for n in g.names if not re.search(r'bushwhack|abandoned|removed', n, re.I)}
    route=[('TH_BASIN' if w=='TH_WH' else w) for w in a['route']]
    lines=[]; total=0; snapped=[]
    for w in route:
        s=g.snap(WP[w],allowed)
        if s is None: problems.append((rep['id'],w,'nosnap')); continue
        snapped.append((w,s[1],s[0]))
        if s[0]>400: problems.append((rep['id'],w,'snapdist %.0f'%s[0]))
    for (w1,n1,_),(w2,n2,_) in zip(snapped,snapped[1:]):
        if n1==n2: continue
        p,d=g.path(n1,n2,allowed)
        if p is None: problems.append((rep['id'],w1+'->'+w2,'nopath')); continue
        lines.append([list(x) for x in p]); total+=d
        if verbose: print('   ',rep['id'],w1,w2,round(d/1000,2))
    return lines, total, problems

if __name__=='__main__':
    osm=json.load(open('raw/osm.json'))
    reports=json.load(open('raw/reports_f.json'))
    g=G(osm['ways'])
    out=[]; problems=[]
    for rep in reports:
        a=R[rep['id']]
        lines,total,pr=route(rep,a,g,'-v' in sys.argv); problems+=pr
        rec=dict(id=rep['id'], date=iso(rep['Date of Hike']), submitted=rep.get('submitted'),
                 author=rep.get('Name',''), peaks=rep.get('Peaks','').replace(', NH',''),
                 trails=rep.get('Trails',''), raw={k:rep.get(k,'') for k in ['Parking/Access Road Notes','Surface Conditions','Recommended Equipment','Water Crossing Notes','Trail Maintenance Notes','Comments']},
                 url='https://www.newenglandtrailconditions.com/nh/viewreport.php?entryid='+rep['id'],
                 lines=lines, km=round(total/1000,1), **{k:v for k,v in a.items() if k not in ('route','trails_override')})
        out.append(rec)
    for p in problems: print('PROBLEM',p)
    for o in out: print(o['id'],o['date'],o['km'],'km',o['peaks'][:50])
    json.dump(out,open('reports_annot.json','w'))
