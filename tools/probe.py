"""One-off: check which candidate careers endpoints answer. Prints one line per candidate."""
import json, time, requests
S = requests.Session(); S.headers.update({"User-Agent": "job-alert-monitor/1.0 (personal job search)", "Accept": "application/json"})
WD = [
 ("Principal","principal.wd5.myworkdayjobs.com","principal","Principal"),
 ("Lincoln Financial","lfg.wd1.myworkdayjobs.com","lfg","LFG_Careers"),
 ("Citizens","citizensbank.wd5.myworkdayjobs.com","citizensbank","Citizens_Careers"),
 ("Citizens","citizens.wd5.myworkdayjobs.com","citizens","Citizens"),
 ("Franklin Templeton","franklintempleton.wd5.myworkdayjobs.com","franklintempleton","Primary-External-1"),
 ("MSCI","msci.wd1.myworkdayjobs.com","msci","MSCI"),
 ("Janus Henderson","janushenderson.wd1.myworkdayjobs.com","janushenderson","JanusHendersonCareers"),
 ("Cboe","cboe.wd1.myworkdayjobs.com","cboe","External_Career_CBOE"),
 ("Morningstar","morningstar.wd5.myworkdayjobs.com","morningstar","Americas"),
 ("BNY","bnymellon.wd5.myworkdayjobs.com","bnymellon","BNY_Careers"),
 ("KKR","kkr.wd1.myworkdayjobs.com","kkr","KKR_Careers"),
 ("Lazard","lazard.wd5.myworkdayjobs.com","lazard","Lazard_Careers"),
 ("Houlihan Lokey","hl.wd1.myworkdayjobs.com","hl","Campus"),
 ("Western Alliance","westernalliancebank.wd5.myworkdayjobs.com","westernalliancebank","WAL"),
 ("East West Bank","eastwestbank.wd5.myworkdayjobs.com","eastwestbank","EWB"),
 ("Intuit","intuit.wd1.myworkdayjobs.com","intuit","Intuit"),
 ("Moody's","moodys.wd5.myworkdayjobs.com","moodys","External"),
 ("Webster Bank","websterbank.wd5.myworkdayjobs.com","websterbank","Webster_Careers"),
 ("Chubb","chubb.wd1.myworkdayjobs.com","chubb","ChubbCareers"),
 ("Brookfield","brookfield.wd3.myworkdayjobs.com","brookfield","Brookfield"),
 ("Nomura","nomura.wd3.myworkdayjobs.com","nomura","Nomura_Americas"),
 ("SMBC","smbcgroup.wd1.myworkdayjobs.com","smbcgroup","SMBC_Americas"),
 ("Edward Jones","edwardjones.wd5.myworkdayjobs.com","edwardjones","EJ"),
 ("Discover","discover.wd5.myworkdayjobs.com","discover","Discover"),
]
def wd(name, host, tenant, site):
    url = f"https://{host}/wday/cxs/{tenant}/{site}/jobs"
    for attempt in range(4):
        try:
            r = S.post(url, json={"appliedFacets": {}, "limit": 20, "offset": 0, "searchText": "analyst"}, timeout=20)
        except Exception as e:
            print(f"WD   {name:18} ERR {type(e).__name__} {host}/{site}"); return
        if r.status_code == 429:
            time.sleep(20 * (attempt + 1)); continue
        break
    info = ""
    if r.status_code == 200:
        try:
            j = r.json(); p = (j.get("jobPostings") or [{}])[0]
            info = f"total={j.get('total')} first={p.get('title','')[:50]!r} loc={p.get('locationsText')!r} bullet={p.get('bulletFields')} path={p.get('externalPath','')[:60]}"
        except Exception as e: info = "notjson"
    else:
        info = r.text[:120].replace("\n", " ")
    print(f"WD   {name:18} {r.status_code} {host} {tenant} {site} | {info}")
    time.sleep(1.5)
    if r.status_code != 200:   # where does the tenant's root lead?
        try:
            g = S.get(f"https://{host}/", timeout=15, allow_redirects=True, headers={"Accept": "text/html"})
            print(f"       root -> {g.status_code} {g.url[:120]}")
        except Exception as e: print(f"       root ERR {type(e).__name__}")
for row in WD: wd(*row)

def show(label, url, pick, **kw):
    try:
        r = S.get(url, timeout=25, **kw)
        out = pick(r.json()) if r.status_code == 200 else r.text[:150].replace("\n", " ")
    except Exception as e:
        out = f"ERR {type(e).__name__}: {e}"[:200]; r = None
    print(f"{label} {getattr(r,'status_code','-')} | {out}")
for b in ("betterment","nubank","addepar1","addepar","squarepointcapital","pdtpartners","fiverings","akunacapital","peak6","flowtraders","oldmissioncapital","interactivebrokers","wise","marqeta1","generalatlantic","clearstreet","arcesium","hrt","sofi","ondeck"):
    show(f"GH   {b:22}", f"https://boards-api.greenhouse.io/v1/boards/{b}/jobs",
         lambda j: f"n={len(j.get('jobs',[]))} loc={(j.get('jobs') or [{}])[0].get('location')} title={(j.get('jobs') or [{}])[0].get('title')!r}")
for b in ("wealthfront","voleon","kraken","plaid"):
    show(f"LEV  {b:22}", f"https://api.lever.co/v0/postings/{b}?mode=json&limit=2",
         lambda j: f"n={len(j)} title={(j or [{}])[0].get('text')!r} loc={((j or [{}])[0].get('categories') or {}).get('location')}")
for b in ("marqeta","mercury","kalshi","column"):
    show(f"ASH  {b:22}", f"https://api.ashbyhq.com/posting-api/job-board/{b}", lambda j: f"n={len(j.get('jobs',[]))} first={(j.get('jobs') or [{}])[0].get('title')!r}")
