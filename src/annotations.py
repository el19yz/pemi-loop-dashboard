"""Manual annotations: Claude's reading of each report. All fields are interpretation
of the verbatim post (kept separately). Codes:
traction: 0 bare boots OK, 1 light (microspikes / rock spikes / Exospikes),
          2 sharp/aggressive spikes (e.g., K10, Hillsound Pro) strongly advised, 3 crampons used/advised
flotation: 0 no snow issue, 1 drifts present but not needed, 2 snowshoes would have helped,
           3 snowshoes needed (postholing / turned back), None = not stated
water: 0 easy, 1 icy rocks / care needed, 2 wade or high water / turned back, None not stated
"""
WP = {  # approximate coordinates, snapped to nearest node of the allowed trails
 "TH_LW":(44.0637,-71.5887), "TH_WH":(44.1006,-71.6816), "TH_BASIN":(44.1101,-71.6808),
 "TH_OBP":(44.1420,-71.6810), "TH_SKOOK":(44.2035,-71.6811), "TH_GARF":(44.2290,-71.6331),
 "TH_GALE":(44.2328,-71.6106), "TH_NTWIN":(44.2380,-71.5480), "TH_ZEAL":(44.2246,-71.4786),
 "TH_HALE":(44.2364,-71.4868), "ZEAL_HUT":(44.1958,-71.4944), "GALE_HUT":(44.1881,-71.5689),
 "GREENLEAF_HUT":(44.1604,-71.6604), "LIB_TENT":(44.1175,-71.6467),
 "FLUME":(44.1088,-71.6279), "LIBERTY":(44.1158,-71.6422), "LHAY":(44.1404,-71.6458),
 "LINCOLN":(44.1488,-71.6446), "TRUMAN":(44.1543,-71.6455), "LAFAYETTE":(44.1607,-71.6444),
 "N_LAF":(44.1680,-71.6430), "GARFIELD":(44.1872,-71.6107), "GALEHEAD":(44.1850,-71.5734),
 "STWIN":(44.1876,-71.5548), "NTWIN":(44.2025,-71.5580), "GUYOT":(44.1681,-71.5340),
 "ZEALAND":(44.1795,-71.5215), "WBOND":(44.1543,-71.5440), "BOND":(44.1529,-71.5312),
 "BONDCLIFF":(44.1406,-71.5409), "OWLS":(44.1441,-71.6050), "HALE":(44.2217,-71.5120),
 "ZEACLIFF":(44.1870,-71.5110), "SHOAL":(44.1490,-71.4560), "WHALEBACK":(44.0872,-71.6194), "GALE_2MI":(44.2120,-71.6010),
}

R = {}
EXCLUDE = {"83997","83890","83802","83808","83796","83762","83597","83596","83589"}  # Hale-only or outside window
def r(id, route, summary, traction, flot, water, water_txt, access, maint, snow, conf="listed", note="", trails=None):
    R[id]=dict(route=route, summary=summary, traction=traction, flotation=flot, water=water,
               water_txt=water_txt, access=access, maint=maint, snow=snow, conf=conf, note=note, trails_override=trails)

r("83994",["TH_WH","LIB_TENT","LIBERTY","FLUME","TH_LW"],
  "Liberty→Flume traverse, out via Osseo/Lincoln Woods. Rock spikes from 2,700 ft on Liberty Spring to 2,400 ft on Osseo; ice minimal.",
  1,0,0,"Liberty Spring crossing easy rock hop.","No parking issues at either trailhead.",
  "Blowdown ~0.3 mi from Flume summit toward Liberty, and ~1.4 mi below Flume on Osseo, both blocking trail. Lincoln Woods work praised.",
  "Trace snow; lower Osseo and Lincoln Woods free of ice/snow.")
r("83991",["TH_ZEAL","ZEAL_HUT","ZEALAND","GUYOT","WBOND"],
  "Zealand, Guyot, West Bond. Bare boots to Zealand Falls Hut, rock spikes after. Some ice, minimal snow not burying rocks. Windy on Guyot.",
  1,0,None,"","Zealand Road gate CLOSED; park in winter lot across Rt 302 (adds road walk).","",
  "Dusting on dirt road; minimal snow up high.",note="Exit route not stated (likely out-and-back).")
r("83990",["TH_GARF","GARFIELD","GALE_HUT","GALEHEAD","GALE_HUT","STWIN","NTWIN","TH_NTWIN"],
  "Garfield→Galehead→Twins. Bare boot ~1 mi below Garfield, then rock spikes, K10s for Garfield summit cone, crampons for the frozen waterfall on Garfield Ridge Trail east of Garfield; sharp spikes from Franconia Brook jct.",
  3,0,1,"Little River rock-hopped with one wet foot; Garfield crossings fine.","Road walks used (gate/parking not detailed).","",
  "½\" fresh snow over hard ice; frozen waterfall near Garfield campsite 'super sketchy'.")
r("83988",["TH_GALE","GALE_HUT","GALEHEAD","GALE_HUT","STWIN","NTWIN","TH_NTWIN"],
  "Galehead and Twins. Icy and snowy but manageable; thick slick ice flows. Best footing between the Twins (pack forming). Icy below N Twin descent.",
  2,0,2,"Waded Gale River (shin-deep) rather than search for rock hop; Little River section also crossed.",
  "Seven Dwarfs motel parking ($10). Beaver Brook near empty; Garfield gate lot half full.",
  "~12+ blowdowns in bottom 1.5 mi of Gale River Trail, all passable.",
  "Mix of bare trail, light snow, snow over ice.")
r("83982",["TH_WH","LIB_TENT","LIBERTY"],
  "Liberty out-and-back. Rock spikes with careful foot placement are sufficient on Liberty Spring.",
  1,0,0,"Bigger crossing is a rock hop.","Plenty of parking (Whitehouse/Flume side).","Trail needs drainage work.","Trace snow, small patches.")
r("83964",["TH_GARF","GARFIELD"],
  "Garfield out-and-back. Hillsounds ~2/3 up; last 0.2 mi very steep and icy; K10s for descent. Recommends sharp spikes for top section.",
  2,0,1,"Rock-hoppable but first crossing glazed early; used overboots to wade.","Parked at Gale River Rd entrance off Rt 3; 1 mi road walk.",
  "One blowdown ~1 mi below summit.","Trace snow near crossings, ice under snow higher.")
r("83955",["TH_LW","OWLS","TH_LW"],
  "Owl's Head via Black Pond/Brutus. Almost no ice; spikes only for steep descent and icy crossing rocks. ~1 in of grippy snow on ridge.",
  1,0,1,"Crossings not easy; used spikes on icy rocks and waders.","USFS fee lot. Lincoln Woods Trail reopened after ~6 months closed.",
  "Branches cleared; a few blowdowns incl. crawl-under on Lincoln Brook Trail.","Negligible snow.",
  conf="inferred",note="Bushwhack segments approximated by OSM 'Black Pond/Brutus Bushwhack' ways.")
r("83954",["TH_SKOOK","N_LAF","LAFAYETTE","LINCOLN","LHAY","TH_OBP"],
  "Skookumchuck→Lafayette→Little Haystack→Falling Waters. Little Haystack to Shining Rock 'icier than ever'; sharp spikes strongly recommended, front points not needed.",
  2,1,0,"Bridged or rock hop.","(Human waste in Skookumchuck lot.)","Couple blowdowns on Skook; fresh cuts on Falling Waters.",
  "A few drifts on ridge, not enough for gaiters.")
r("83948",["TH_OBP","GREENLEAF_HUT","LAFAYETTE","LINCOLN"],
  "OBP to Lafayette/Lincoln. Refrozen ice throughout; used sharpest Hillsounds. Less snow than prior week; calm winds.",
  2,0,None,"","","","Thin snow; mostly ice.",note="Return route assumed same way.")
r("83911",["TH_LW","BONDCLIFF","BOND","WBOND","BOND","GUYOT","ZEALAND","ZEAL_HUT","TH_ZEAL"],
  "Lincoln Woods→Bonds→Zealand traverse. Spikes from Mt Bond until near Zealand Falls Hut: very thick ice, 'good spikes' needed.",
  2,0,1,"Crossed East Branch on the downed tree (iced; spikes worn). Thin ice on many crossing rocks.","Car spot at Zealand TH (road open Dec 6).",
  "Several step-over blowdowns.","Little snow; thick ice Bond→Zealand.")
r("83903",["TH_NTWIN","NTWIN","STWIN","NTWIN","TH_NTWIN"],
  "Twins out-and-back. Spikes from 3.3 mi; ice caused by runoff; afternoon sun improved traction.",
  1,0,2,"Some waded Little River (incl. author), others rock-hopped.","","","Frozen runoff, small snow patches.")
r("83902",["TH_BASIN","LIB_TENT","LIBERTY","FLUME"],
  "Liberty and Flume. Bare boots to tentsite, spikes after; lower trail muddy on return as ground thawed.",
  1,0,0,"Easy to cross.","Lots of parking.","","Trace snow.",note="Return route assumed via Liberty Spring.")
r("83900",["TH_GALE","GALE_HUT","GALEHEAD"],
  "Galehead. Ice began just before Gale River/Garfield Ridge jct; recommends sharp spikes; hut→summit slick but OK with microspikes.",
  1,0,1,"Easy rock hop; icy rocks.","Gale River road still open (Dec 6).","A few climbable blowdowns on Gale River Trail.","Little snow.")
r("83899",["TH_ZEAL","ZEAL_HUT","ZEACLIFF","ZEALAND"],
  "Zealand. Ice 'rules the day'; spikes ~3,400 ft. Worst luge: Zeacliff Pond Spur to height of land past ladders. No snow even on summit. Rain forecast next day.",
  1,0,1,"All fine but black ice on rocks; author fell in at an untested submerged rock. Whitewall crossing above hut: entry/exit hardest.",
  "Zealand Road open (Dec 6).","Fresh large rotten blowdown ~1 mi in on Zealand Trail.","No snow.")
r("83904",["TH_GARF","GARFIELD"],
  "Garfield out-and-back. Traction on at 4 mi; summit socked in; afternoon sun softened ice. Well-trodden path toward Galehead.",
  1,0,None,"","","","Small snow/ice patches.")
r("83884",["TH_BASIN","LIB_TENT","LIBERTY","FLUME","LIBERTY","LHAY","LINCOLN","LAFAYETTE","GREENLEAF_HUT","TH_OBP"],
  "Basin→Liberty→Flume, then ridge north to Lafayette, down OBP. Grippy snow until Little Haystack; sketchy ice/rock off Lincoln; frozen-river approach to hut; OBP below hut an ice luge (~0.75 mi). Good spikes or crampons for OBP descent.",
  2,1,None,"","Parked Falling Waters TH, biked to Basin.","12\" tree down on bike path ~1 mi from Lafayette Place.",
  "Deeper drifts Liberty→Lafayette (gaiters wanted); 'nothing that would warrant snowshoes'.",
  conf="inferred",note="Order of Flume Slide vs Liberty Spring unclear; route drawn up Liberty Spring with Flume out-and-back.")
r("83883",["TH_NTWIN","NTWIN","STWIN","NTWIN","TH_NTWIN"],
  "Twins. Clear line where ice becomes prevalent; thick ice, sharp spikes. Above 4,000 ft crunchy snow improved footing.",
  2,0,2,"One rock-hopped in spikes; most waded with boot covers.","N Twin lot: ~10 cars, no fee.","A few blowdowns between peaks; upper trail needs brushing.","Crunchy snow over ice above 4,000 ft.")
r("83874",["TH_GARF","GARFIELD"],
  "Garfield. Light traction from end of 3rd switchback; thin frozen granular over ice made the summit 0.2 easy.",
  1,0,1,"Bypassed icy first crossing via herd path to snowmobile bridge; second crossing narrow, one icy rock.","Gale River Road open (Dec 3).","","Thin frozen granular.")
r("83871",["TH_LW","BONDCLIFF","BOND","WBOND"],
  "Bondcliff, Bond, West Bond. Rock spikes from 4K; enough snow from scrub to West Bond for easy travel. Studs/Exospikes/rock spikes sufficient.",
  1,0,1,"East Branch 'Giving Tree' frosted/glazed: wear spikes. Bondcliff Trail crossings easy rock hops.","Fee lot; 2 cars 6:30 AM.","","Thin snow cover above scrub.",note="Return assumed same way.")
r("83865",["TH_ZEAL","ZEAL_HUT","ZEACLIFF","ZEALAND","GUYOT","WBOND","BOND","BONDCLIFF","TH_LW"],
  "Zealand→Bonds→Lincoln Woods traverse. Packed snow over ice Zealand to Bondcliff; drifts on Guyot mostly supportive; bony Bond→Bondcliff.",
  1,1,2,"All crossings glazed. Whitewall above hut tricky. East Branch tree crossing sketchy (iced); water too high for most to ford; one forded in waders.",
  "Car spot; $5 fee; restrooms open at Zealand.","Chief cleared West Bond spur blowdowns; a few others.","Packed snow over ice; some drifts on Guyot.")
r("83862",["TH_GARF","GARFIELD"],
  "Garfield. Ice patches from 2.5–3 mi; snow-packed (3 in) last 0.7 mi; summit rock mostly bare.",
  1,0,1,"Rock hop with care; some icy.","Gale River Road open (Dec 2).","","~3 in snow near top.")
r("83859",["TH_ZEAL","ZEAL_HUT","ZEALAND","GUYOT","WBOND","BOND"],
  "Zealand to Bond. Lots of ice past hut; snow near Zealand. Drifts with some postholing around Guyot's south peak; snowshoes carried, not used.",
  1,2,1,"Whitewall Brook above hut tricky (slightly higher water, ice on rocks). Other crossings icy; used tall rocks and poles.",
  "Zealand Road open (Dec 1).","","Drifts and postholing near Guyot.",note="Exit not stated; drawn to Bond.")
r("83852",["TH_HALE","HALE","ZEAL_HUT","ZEACLIFF","ZEAL_HUT","TH_ZEAL"],
  "Hale and Zealand (approached via Lend-a-Hand/Twinway). Exospikes from halfway up Hale Brook to the hut on exit; mix of ice, snow, mud, water up high.",
  1,0,1,"Minimal difficulty; spikes helped on icy rocks.","Zealand Rd open; plenty of parking.","","Mixed.",conf="inferred",
  note="Peak 'Zealand' listed but Zealand Spur not in trails; drawn to Zeacliff on Twinway.")
r("83851",["TH_GARF","GARFIELD","GALE_HUT","GALEHEAD","GALE_HUT","STWIN","NTWIN","TH_NTWIN"],
  "Garfield→Galehead→Twins. Spikes 3,000 ft until ~2,500 ft descending N Twin; very icy Garfield–Galehead, crunchy snow on Galehead/S Twin climbs; most snow between the Twins (gaiters needed).",
  1,1,2,"Waterfall near Garfield tentsite iced; stepping in water safest. Waded Little River (mid-shin; E. Branch Pemi gauge ~4.75 ft).",
  "Bike shuttle; dragged a log off Haystack Rd.","~14\" tree across N Twin Trail ~0.5 mi below lookout.","Most snow between Twins.")
r("83843",["TH_OBP","GREENLEAF_HUT","LAFAYETTE"],
  "Lafayette in freezing rain→snow. OBP above 3,000 ft 'as icy as ever'; cheap micros/rock spikes may not cut it. Significant drifting above treeline; turned back at base of Lafayette due to -7°F windchill, near-zero visibility.",
  2,2,None,"","Parking-lot frozen.","",
  "Snow not deep enough for snowshoes on approach, but would have been nice above treeline / Franconia Ridge with significant drifting.",
  note="Did not summit (turned back at base of Lafayette cone per text, although peak listed).")
r("83858",["TH_GALE","GALE_2MI"],
  "Galehead attempt turned back ~2 mi in due to high water after ~24 h rain.",
  0,0,2,"High water at North Branch Gale River sub-branch crossing (~2.0 mi); frosty rock edges.","Gale River Loop Road open (Nov 30).","","No snow low.",
  conf="inferred",note="Partial route to ~2 mi on Gale River Trail.")
r("83841",["TH_GARF","GARFIELD"],
  "Garfield. Sticky snow filling rocks up high; drifts by the tower; poles sufficient on steep part.",
  0,1,0,"Easy.","6 cars.","Water bars clear.","Wet/sticky snow.")
r("83825",["TH_GARF","GARFIELD"],
  "Garfield. Snow from halfway; bare-booted up, spikes down to 5th switchback; snow melting.",
  1,0,0,"Easy rock hop.","Gate open; 8 cars.","Trail in good shape.","Patchy snow.")
r("83818",["TH_OBP","GREENLEAF_HUT","LAFAYETTE","LINCOLN","LHAY","TH_OBP"],
  "Franconia Ridge loop clockwise. Spikes from hut up; dustings to drifts of a couple feet; strong winds obscured tracks — watch navigation.",
  1,1,0,"Only one crossing on Falling Waters since re-route; not difficult.","Plenty of parking.","Recent trail work looks great.",
  "Dusting to ~2 ft drifts on ridge; tracks blowing in.")
r("83815",["TH_NTWIN","NTWIN","STWIN","GUYOT","WBOND","BOND","BONDCLIFF","BOND","GUYOT","ZEALAND","ZEAL_HUT","TH_ZEAL"],
  "N Twin→Bonds→Zealand traverse. Snow line ~3,400 ft, 2–3 in by 3,900 ft; drifts near Guyot knee-to-hip deep for short stretches.",
  1,2,1,"N Twin Trail crossing tough but doable.","Haystack and Zealand roads open (Nov 28).","",
  "Knee-to-hip drifts near Guyot (short).",conf="inferred",note="Order of Bond/Bondcliff out-and-back inferred.")
r("83810",["TH_BASIN","LIB_TENT","LIBERTY","FLUME"],
  "Liberty/Flume in nasty weather. Rock spikes from tentsite; 2–4 in fresh wet snow on ridge, slush balling; very windy.",
  1,1,0,"Easy rock hops.","Basin lot large; bathrooms closed.","Water bars recently cleaned.","2–4 in fresh wet snow.")
r("83794",["TH_BASIN","LIB_TENT","LIBERTY","FLUME"],
  "Liberty/Flume sunrise run. Trail runners; spikes unused — optional for ~5 min on final Liberty approach.",
  0,0,0,"Easy rock hops.","Basin northbound restrooms closed for winter.","","Minimal.")
r("83776",["TH_GARF","GARFIELD"],
  "Garfield. Spikes needed only for top five minutes 'but you REALLY need them' (nasty ice above first tall scramble).",
  1,0,0,"Easy hops.","Gate open.","Trail immaculate.","None.")
r("83770",["TH_ZEAL","ZEAL_HUT","SHOAL"],
  "Shoal Pond Peak bushwhack via Thoreau Falls Trail. Dry, minor mud; light flurries.",
  0,0,0,"No issues at Thoreau Falls.","Zealand Road open.","Trails in terrific shape.","Flurries only.",
  conf="inferred",note="Adjacent to loop (interior of Pemi). Bushwhack endpoint approximate.")
r("83769",["TH_GARF","GARFIELD"],
  "Garfield. Light powder; Garfield Ridge Trail top half from junction dicey with ice; spikes recommended from junction.",
  1,0,0,"None significant.","6th car; roadside room.","All clear.","Light sparse powder.")
r("83763",["TH_OBP","LHAY","LINCOLN","LAFAYETTE","GREENLEAF_HUT","TH_OBP"],
  "Falling Waters→ridge→OBP. Rock spikes sufficed but hard black ice patches; consolidated drifts supported the author.",
  1,1,1,"Falling Waters' remaining crossing easy; ice on rocks.","Plenty of parking.","4–5 blowdowns on Falling Waters.","Consolidated drifts up top.")
r("83755",["TH_LW","OWLS","TH_LW"],
  "Owl's Head. Wet, minor mud; well-trodden; a little snow/ice at summit.",
  0,0,0,"East Branch 'Oak Tree' crossing aid reliable; other crossings easy.","Lot ~15 cars.","A few blowdowns; one on Lincoln Brook not step-over.","Trace at summit.",
  conf="inferred",note="Out via Black Pond bushwhack, back via Lincoln Brook/Franconia Brook.")
r("83752",["TH_ZEAL","ZEAL_HUT","ZEACLIFF","ZEALAND","GUYOT","WBOND","BOND","BONDCLIFF","TH_LW"],
  "Zealand→Bonds→Lincoln Woods. Mud/standing water past Zeacliff; continuous snow/ice near Guyot with minor postholes; Bond→Bondcliff mostly clear.",
  1,1,0,"Low water; rock-hopped East Branch south of the bluff (Lincoln gauge 3.59 ft, 59 cfs).","Zealand Rd open.","Leaners/deadfall easy.",
  "Minor postholes near Guyot.",note="Bushwhack crossing of East Branch not drawn exactly.")
r("83747",["TH_BASIN","LIB_TENT","LIBERTY","FLUME","WHALEBACK"],
  "Liberty→Flume→Whaleback via Old Osseo. Snow after campsite, more on ridge; Flume side nearly snow-free.",
  1,0,0,"No issues.","Parked at Basin and Clearbrook condos.","Some brushing on upper Osseo.","Snow on ridge; Flume side ~0.",
  conf="inferred",note="Whaleback bushwhack approximated; exit route not drawn.")
r("83740",["TH_SKOOK","N_LAF"],
  "Lafayette attempt via Skookumchuck; turned back on Garfield Ridge Trail below summit (ice, thin snow, no poles).",
  1,0,None,"","Very empty lot.","","Snow/ice patches from ~4,100 ft.",conf="inferred",note="Turnaround point approximate.")
r("83753",["TH_BASIN","LIB_TENT","LIBERTY","FLUME"],
  "Liberty/Flume. Exospikes from Liberty Springs campsite on minimal slippery snow; summits bare.",
  1,0,0,"Easy rock hop.","Parked at Basin.","","Minimal.")
r("83743",["TH_NTWIN","NTWIN","STWIN","GALE_HUT","GALEHEAD","GALE_HUT","TH_GALE"],
  "Twins→Galehead→Gale River. Snow from ~4,000 ft; rock spikes until Galehead Hut; Frost/GRT/Gale River no traction needed.",
  1,0,0,"Little River easily rock-hopped (Nov 21).","N Twin TH full by 11:30.","","Light snow/ice.")
r("83735",["TH_ZEAL","ZEAL_HUT","ZEALAND","GUYOT","WBOND","BOND","BONDCLIFF","TH_LW"],
  "Zealand→Bonds traverse. No comments; structured fields only: dry/trace snow/slush.",
  None,0,0,"Crossing above Zealand Hut easy; used downed tree on East Branch to East Side Trail.","Zealand Road open.",
  "LOT of downed trees on Bondcliff Trail from summit to Lincoln Woods.","Trace.")
r("83727",["TH_BASIN","FLUME","LIBERTY","LIB_TENT"],
  "Flume Slide up, Liberty Spring down. Slide clear of snow but wet slabs; snow on north-facing ridge slopes; spikes on and off.",
  1,0,None,"","Lots of room in Basin lot.","Trails in good shape.","Snow on north-facing slopes only.")
r("83720",["TH_NTWIN","NTWIN"],
  "North Twin. Snow/ice line ~4,000 ft; author bare-booted, most others spiked.",
  0,0,0,"Low water, easy rock hop.","Full lot by 9 AM.","Trail adopter cleared blowdowns and drainages.","Patchy below 4,000 ft.")
r("83703",["TH_OBP","GREENLEAF_HUT","LAFAYETTE","LINCOLN","LHAY","TH_OBP"],
  "Franconia Ridge loop clockwise in wind (~35 mph). Spikes 0.25 below hut; deeper snow near hut/Lafayette, packing out; drifts on ridge.",
  1,1,0,"All easy rock hops.","Plenty of room, no fee.","","Drifted snow, packing out.")
r("83707",["TH_OBP","GREENLEAF_HUT","LAFAYETTE","LINCOLN","LHAY","TH_OBP"],
  "Franconia Ridge loop. Spikes only; inches of snow, more on Falling Waters than OBP.",
  1,0,0,"Low water on Falling Waters.","","Praises trail work; notes shortcutting on FW.","Inches.")
r("83700",["TH_OBP","GREENLEAF_HUT","LAFAYETTE","LINCOLN","LHAY","TH_OBP"],
  "Franconia Ridge loop. Spikes 3,800→3,500 ft; carried snowshoes, only considered them on Lafayette climb; drifts but broken out.",
  1,1,0,"No issues.","Plenty of parking.","3–4 leaners on Falling Waters.","Drifts, broken out.")
r("83696",["TH_OBP","GREENLEAF_HUT","LAFAYETTE","LINCOLN","LHAY","TH_OBP"],
  "Franconia Ridge loop without spikes. Packed snow up Lafayette; drifts between peaks where snowshoes 'may help, but not necessary'.",
  0,1,None,"","Plenty of parking.","Good trail work.","Drifts between peaks.")
r("83691",["TH_BASIN","LIB_TENT","LIBERTY","FLUME"],
  "Liberty/Flume. Exospikes from tentsite; ridge slushy, Liberty–Flume a 'slush fest'; summits partly bare.",
  1,0,0,"All easy rock hops.","Basin: no fee; bathrooms closed.","","Slush.")
r("83678",["TH_NTWIN","NTWIN","STWIN","NTWIN","TH_NTWIN"],
  "Twins. Bare boots most of day on grippy snow; slush below 4,000 ft on descent.",
  0,0,0,"All crossings easily rock-hopped incl. Little River.","No fee; road seasonal.","12–15 blowdowns from ~0.5 mi below N Twin to S Twin; some require going around.","Grippy snow up high.")
r("83687",["TH_ZEAL","ZEAL_HUT","ZEALAND"],
  "Day 1 of Zealand–Bonds traverse, overnight Guyot Shelter. Spikes carried, not used.",
  0,0,0,"Easy rock hopping.","Zealand Road open; 4 cars.","Good condition.","Wet/sticky snow.",
  note="Mentions overnight at Guyot Shelter (no water-source notes).")
r("83671",["TH_GARF","GARFIELD"],
  "Garfield. Snow from below 3,000 ft, covering trail from Halfway Rock; rock spikes for summit steeps.",
  1,0,0,"Easy rock hopping, low water.","Lot 3/4 full 8:30 AM.","Great shape.","Shallow snow.")
r("83661",["TH_BASIN","LIB_TENT","LIBERTY","FLUME"],
  "Liberty/Flume, first up. Unbroken but only a couple inches; microspikes for descents; snowshoes carried unused.",
  1,0,0,"All easily rock-hoppable; water not frozen low.","Lots of spots 6 AM.","A few blowdowns on ridge.","≤ 2 in, unbroken.")
r("83654",["TH_GALE","GALE_HUT","GALEHEAD","GALE_HUT","STWIN","NTWIN","TH_NTWIN"],
  "Galehead→Twins. 3–4 in on Galehead, 6–12 in on the Twins (some drifted); rock spikes up S Twin ('too bony for snowshoes').",
  1,1,0,"Easy; Little River rock-hopped in bare boots (low water).","Both roads open (Nov 16).","Couple blowdowns on N Twin Trail.","6–12 in on Twins.")
r("83645",["TH_NTWIN","NTWIN","STWIN","GALE_HUT","GALEHEAD","GALE_HUT","TH_GALE"],
  "Twins→Galehead in snow/sleet/rain. Most snow between the Twins and on Twinway 0.9; still 'too bony for snowshoes'; slush under fresh snow very slippery.",
  1,1,0,"Little River tame, easy rock hop.","Plenty of parking.","Ice-broken blowdown on North Twin Spur.","Fresh snow over slush.")
r("83639",["TH_OBP","GREENLEAF_HUT","LAFAYETTE"],
  "Lafayette attempt; turned around ~4,800 ft: lost cairns, snow above knee height at times; 'snowshoes would have helped'.",
  1,3,None,"","","","2–3 in low; drifts above knee above treeline.",conf="inferred",note="Turnaround approx 4,800 ft; line drawn to summit for display.")
r("83638",["TH_OBP","LHAY","LINCOLN"],
  "Falling Waters→ridge; turned back after Lincoln. Postholing knee–thigh deep Little Haystack→Lincoln; 'snowshoes are definitely needed above treeline'.",
  1,3,None,"","","","Loose powder, deep drifts; tracks blown over in minutes.")

# --- refresh 2026-12-15
r("84029",["TH_NTWIN","NTWIN","STWIN","NTWIN","TH_NTWIN"],
  "N Twin, S Twin, and Southwest Twin bushwhack (1 mi from Twinway). Bare boots to ~3,500 ft, then ice floes; 3–4 in powder over a thin frozen layer on N Twin Spur/Twinway; 'no need for snowshoes up there yet'.",
  1,1,2,"Little River: one waded in waders; one in spikes on icy rocks, feet a little wet.","$10 parking at Seven Dwarfs.","",
  "3–4 in powder over thin frozen layer above ~3,500 ft.",conf="inferred",note="Southwest Twin bushwhack not drawn; route drawn to S Twin.")
r("84019",["TH_OBP","GREENLEAF_HUT","LAFAYETTE","LINCOLN","LHAY","TH_OBP"],
  "Franconia Ridge loop CW. Bare boots ~1.6 mi up OBP, then spikes; Falling Waters had significant ice flows / boiler ice from Little Haystack to Shining Rock jct. Warns many people ascending late without gear.",
  1,0,0,"Passable without issue.","Plenty of parking 7:30 AM.","A few small blowdowns on Falling Waters near Shining Rock jct.","Frozen granular; ice.")
r("84017",["TH_LW","OWLS","TH_LW"],
  "Owl's Head via Black Pond bushwhack and slide, down Brutus. Slide fine except a 15–20 ft section of thick glaze ice that trail crampons couldn't handle; bypassed through trees.",
  2,0,1,"Three crossings; ice glaze on most rocks; water too high/cold to wade; pole balancing needed.","Plenty of parking at Lincoln Woods.","A few blowdowns; trails in good shape.","Little snow.",
  conf="inferred",note="Slide/bushwhack segments approximated.")
r("84014",["TH_OBP","LHAY","LINCOLN"],
  "Lincoln out-and-back via Falling Waters. Usual sketchy ice bulges near treeline; dull rock spikes barely bit, switched to full crampons for descent (K-10s would also work).",
  3,0,0,"Easy hop.","","","Trace snow, blue ice.",note="Return same way.")
r("84010",["TH_BASIN","LIB_TENT","LIBERTY","FLUME"],
  "Liberty/Flume. Bare boots to campsite, Hillsound spikes above; author went ankle-deep once on a thin-iced rock.",
  1,0,1,"All rock-hoppable, some rocks thinly iced.","Plenty of room at Basin lot.","One large spruce blowdown between Liberty and Flume; bushwhack around it exists.","Trace snow.")

r("84044",["TH_HALE","HALE","ZEAL_HUT","ZEACLIFF","ZEALAND","GUYOT","WBOND","BOND","BONDCLIFF","TH_LW"],
  "Hale→Bonds→Lincoln Woods traverse after heavy rain and thaw: 'spring conditions'. Bare to partway up Zeacliff, then rock spikes; wet ice flows and exposed rock above ~3,000 ft; bare from below Bond down Bondcliff and out Lincoln Woods.",
  1,0,2,"Very high; the Whitewall Brook crossing up Twinway from Zealand Falls Hut was 'extremely dangerous and essentially impassable' (caretaker advised against it); party bushwhacked upstream to a log crossing.",
  "Zealand Road closed (bare road walk).","","Small snow/ice patches; wet ice flows above ~3,000 ft; thawed mud.",conf="inferred",note="Trail list not given; route inferred from peaks.")

# --- refresh 2026-12-21 (hand annotations while the Claude API step had no credits)
r("84061",["TH_OBP","GREENLEAF_HUT","LAFAYETTE"],
  "Lafayette via OBP in fresh snow: 'snowshoes were the right call'; final push up Lafayette drifted and deep. Most barebooters turned at the hut; Falling Waters barely tracked.",
  None,3,None,"","","","Packed and unpacked powder, drifts, postholes.",note="Out-and-back on OBP.")
r("84095",["TH_LW","OWLS"],
  "Owl's Head via Black Pond bushwhack and Brutus. Exospikes from the start; a few inches of loose snow over mud/water, deeper higher; snowshoes very helpful on the ridge.",
  1,2,1,"Challenging rock hops with some key rocks slightly submerged; spikes and poles helped, feet a little wet.","","","Loose powder, breakable crust, significant mud.",
  conf="inferred",note="Bushwhack segments approximated.")
r("84083",["TH_OBP","GREENLEAF_HUT","LAFAYETTE","LINCOLN","LHAY","TH_OBP"],
  "Franconia Ridge loop. OBP well tracked to the hut; deep drifts around Lafayette's summit on Greenleaf and FRT; much of the ridge exposed rock. Group of six in spikes, never needed snowshoes.",
  1,1,0,"No problems crossing Dry Brook on Falling Waters.","Parking lot icy.","One blowdown low on OBP.","Mixed ice, packed and unpacked powder, drifts near Lafayette.")
r("84081",["TH_BASIN","LIB_TENT","LIBERTY","FLUME"],
  "Liberty/Flume via bike path and Liberty Spring. Mostly packed snow; Exospikes up and down Liberty; deeper between Liberty and Flume, spikes or snowshoes both fine (not deep enough to posthole).",
  1,1,0,"All running, clear rock paths across.","~3 cars at Basin lot 7:30 AM, ~10 in the afternoon.",
  "Bike path littered with branches/small blowdowns; large 8-10 in pine down between Liberty and Flume with a herd path around it.","Packed powder; a bit deeper Liberty→Flume.")
EXCLUDE |= {"84054"}  # Franconia Falls / Black Pond, stayed below 2,000 ft; no loop section

# Snow line / traction-switch elevation (ft) as stated in each report (ascending, where traction went on or snow/ice began)
SNOWLINE = {"84044":3000,"84029":3500,"83994":2700,"83884":3600,"83883":4000,"83851":3000,"83843":3000,"83815":3400,
            "83740":4100,"83743":4000,"83727":3900,"83720":4000,"83700":3800,"83678":4000,"83671":3000}
for _k in R: R[_k].setdefault('snowline_ft', SNOWLINE.get(_k))

# --- automatic annotations (src/auto_annotate.py); manual entries above always win
R_MANUAL = dict(R); EXCLUDE_MANUAL = set(EXCLUDE)
import json as _json, os as _os
if _os.path.exists('raw/annotations_auto.json'):
    _auto = _json.load(open('raw/annotations_auto.json'))
    for _k, _v in _auto.get('R', {}).items():
        if _k not in R_MANUAL and _k not in EXCLUDE_MANUAL: R[_k] = _v
    EXCLUDE |= set(_auto.get('exclude', [])) - set(R_MANUAL)
    PENDING = {k: v for k, v in _auto.get('pending', {}).items() if k not in R and k not in EXCLUDE}
else:
    PENDING = {}
