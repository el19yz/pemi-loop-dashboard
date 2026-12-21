"""Build a trail graph from OSM ways and route reports through it."""
import json, heapq, math

ALIAS = {
 "garfield trail":"Mount Garfield Trail","mt. garfield trail":"Mount Garfield Trail",
 "liberty spring":"Liberty Spring Trail","bike path":"Franconia Notch Bike Path",
 "old bridal path":"Old Bridle Path","pemi east side trail":"East Side Trail",
 "east side trail":"East Side Trail","firewarden's trail":"Fire Warden's Trail",
 "fire warden’s trail":"Fire Warden's Trail","firewarden’s trail":"Fire Warden's Trail",
 "zealand spur":"Mt Zealand path","zeacliff pond spur":"Zeacliff Pond Trail",
 "beaver xc trail":"Beaver XC Ski Trail","n twin trail":"North Twin Trail",
 "lend-a-hand trail":"Lend-a-Hand Trail","owls head path":"Owls Head Path",
 "old osseo trail":"Old Osseo Trail (abandoned)",
 "obp":"Old Bridle Path","frt":"Franconia Ridge Trail","lst":"Liberty Spring Trail",
}
EXTRA = {"East Side Trail":["East Side Road"],
         "Thoreau Falls Trail":["Thoreau Falls Trail (Bridge Removed 2019)"],
         "Owls Head Path":["Brutus Bushwhack","Black Pond Bushwhack"],
         "Gale River Trail":["Gale River Road"],"Mount Garfield Trail":["Gale River Road"]}

def hav(a,b):
    R=6371000; la1,lo1=map(math.radians,a); la2,lo2=map(math.radians,b)
    h=math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 2*R*math.asin(math.sqrt(h))

class G:
    def __init__(self, ways):
        self.names={w['n'] for w in ways}
        self.adj={}  # node -> list of (node, dist, name)
        for w in ways:
            c=[tuple(p) for p in w['c']]
            for a,b in zip(c,c[1:]):
                d=hav(a,b)
                self.adj.setdefault(a,[]).append((b,d,w['n']))
                self.adj.setdefault(b,[]).append((a,d,w['n']))
        # join near-coincident nodes of different ways (<15 m) to fix OSM gaps
        nodes=list(self.adj)
        grid={}
        for n in nodes: grid.setdefault((round(n[0],3),round(n[1],3)),[]).append(n)
        for n in nodes:
            k=(round(n[0],3),round(n[1],3))
            for dx in (-0.001,0,0.001):
                for dy in (-0.001,0,0.001):
                    for m in grid.get((round(k[0]+dx,3),round(k[1]+dy,3)),[]):
                        if m!=n and hav(n,m)<15 and not any(x[0]==m for x in self.adj[n]):
                            self.adj[n].append((m,hav(n,m),'_link'))
                            self.adj[m].append((n,hav(n,m),'_link'))

    def resolve(self, trails):
        out=set()
        for t in trails:
            k=t.strip().lower()
            n=ALIAS.get(k)
            if not n:
                for nm in self.names:
                    if nm.lower()==k: n=nm
            if n:
                out.add(n); out.update(EXTRA.get(n,[]))
        return out

    def snap(self, pt, allowed):
        best=None
        for n,edges in self.adj.items():
            if any(e[2] in allowed for e in edges):
                d=hav(n,pt)
                if best is None or d<best[0]: best=(d,n)
        return best

    def path(self, a, b, allowed):
        allowed=set(allowed)|{'_link'}
        dist={a:0}; prev={}; pq=[(0,a)]
        while pq:
            d,u=heapq.heappop(pq)
            if u==b: break
            if d>dist[u]: continue
            for v,w,nm in self.adj[u]:
                if nm not in allowed: continue
                nd=d+w
                if nd<dist.get(v,1e18): dist[v]=nd; prev[v]=u; heapq.heappush(pq,(nd,v))
        if b not in dist: return None,None
        p=[b]
        while p[-1]!=a: p.append(prev[p[-1]])
        return p[::-1], dist[b]
