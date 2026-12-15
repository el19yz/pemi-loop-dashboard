// Run in the built-in browser on https://www.newenglandtrailconditions.com/nh/ .
// Replace __KNOWN__ with a JSON array of report ids already stored, __CUTOFF__ with 'YYYY-MM-DD'.
const KNOWN=new Set(__KNOWN__), CUTOFF='__CUTOFF__';
const MON={Jan:1,Feb:2,Mar:3,Apr:4,May:5,Jun:6,Jul:7,Aug:8,Sep:9,Oct:10,Nov:11,Dec:12};
const Y=new Date().getFullYear();
function iso(s){const m=s.match(/(\w{3})\w*\.? (\d+)(?:, (\d{4}))?/);if(!m)return null;let y=m[3]?+m[3]:Y;const mo=MON[m[1]];if(!m[3]&&mo>new Date().getMonth()+1)y--;return `${y}-${String(mo).padStart(2,'0')}-${String(+m[2]).padStart(2,'0')}`}
async function page(l1){const h=await (await fetch('index.php?limit1='+l1+'&limit2='+(l1+50))).text();const d=new DOMParser().parseFromString(h,'text/html');return [...d.querySelectorAll('tr')].filter(tr=>tr.querySelectorAll('tr').length==0&&tr.querySelector('a[href*=viewreport]')).map(tr=>{const a=tr.querySelector('a[href*=viewreport]');const c=[...tr.querySelectorAll('td')].map(t=>t.innerText.trim());return {id:a.getAttribute('href').match(/\d+/)[0],title:c[1],dcell:c[2],surf:c[3],date:iso(c[2])}})}
let listing=[];for(let i=0;i<1000;i+=50){const p=await page(i);if(!p.length)break;listing=listing.concat(p);if(p.every(r=>r.date&&r.date<CUTOFF))break;}
listing=[...new Map(listing.map(r=>[r.id,r])).values()].filter(r=>r.date>=CUTOFF);
const re=/Flume|Liberty|Lincoln|Lafayette|Garfield|Galehead|Twin|Bond|Owl|Zealand|Guyot|Franconia|Osseo|Wilderness|Thirteen|Pemi|Haystack|Truman|Whaleback|Shoal|Skookumchuck|Gale River/i;
const excl=/Hancock|Carrigain|Chocorua|Kearsarge|Cannon|Pemigewasset Trail|Smith Pond|Tremont|Avalon|Kedron|Haystack Mountain \(|Lincoln Trail/;
const cand=listing.filter(r=>re.test(r.title)&&!excl.test(r.title)&&!KNOWN.has(r.id));
const labels=['Peaks','Trails:','Date of Hike:','Parking/Access Road Notes:','Surface Conditions:','Recommended Equipment:','Water Crossing Notes:','Trail Maintenance Notes:','Dog-Related Notes:','Bugs:','Lost and Found:','Comments:','Name:','E-Mail:','Date Submitted:'];
const details=[];
for(const r of cand){const h=await (await fetch('viewreport.php?entryid='+r.id)).text();const d=new DOMParser().parseFromString(h,'text/html');d.querySelectorAll('script,ins').forEach(e=>e.remove());const t=d.body.innerText;const o={id:r.id};
 for(let i=0;i<labels.length-1;i++){const a=t.indexOf('\n'+labels[i]);const b=t.indexOf('\n'+labels[i+1],a+1);if(a>=0&&b>a)o[labels[i].replace(':','')]=t.slice(a+labels[i].length+1,b).replace(/<!--[\s\S]*?-->/g,'').replace(/google_ad[\s\S]*?\/\/-->/,'').trim();}
 const m=t.match(/Date Submitted:\s*([\d-]+)/);o.submitted=m&&m[1];delete o['E-Mail'];details.push(o);}
JSON.stringify({listing:listing.map(r=>[r.id,r.title,r.dcell,r.surf]),details})
