#!/usr/bin/env python3
"""Daily merge of listings from AUTHORISED sources (feeds/APIs/CSV you have permission to use) into data/listings.json.
New items are added. Items stay until the source marks them sold/rented, or they disappear from the feed for MAX_MISSING runs.
Manual items (manual:true) are never auto-removed."""
import json,csv,io,hashlib,datetime,urllib.request
MAX_MISSING=3
today=datetime.date.today().isoformat()
L=json.load(open("data/listings.json",encoding="utf-8"));by={x["id"]:x for x in L}
def get(url):
    r=urllib.request.Request(url,headers={"User-Agent":"SPAB-Listing-Sync/1.0"})
    return urllib.request.urlopen(r,timeout=30).read().decode("utf-8")
def dig(o,p):
    for k in filter(None,p.split(".")):o=o[k]
    return o
for s in json.load(open("data/sources.json",encoding="utf-8")):
    if not s.get("enabled"):continue
    seen=set()
    try:
        raw=get(s["url"])
        rows=list(csv.DictReader(io.StringIO(raw))) if s["format"]=="csv" else dig(json.loads(raw),s.get("itemsPath",""))
    except Exception as e:
        print("skip",s["name"],e);continue
    m=s["map"]
    for r in rows:
        g=lambda k:r.get(m.get(k,""),"")
        url=g("url");title=g("title")
        if not title:continue
        i=s["name"][:3].lower()+hashlib.md5((url or title+str(g("price"))).encode()).hexdigest()[:10];seen.add(i)
        imgs=g("images");imgs=imgs if isinstance(imgs,list) else [x for x in str(imgs).split("|") if x]
        st="sold" if str(g("status")).lower() in("sold","rented","closed") else "available"
        n=by.get(i) or {"id":i,"firstSeen":today,"featured":False,"manual":False}
        n.update(title=title,purpose=(g("purpose") or "sale").lower(),type=(g("type") or "house").lower(),city=g("city") or "Multan",area=g("area"),size=g("size"),description=g("description"),images=imgs,price=int(float(str(g("price") or 0).replace(",","") or 0)),beds=int(float(g("beds") or 0)),baths=int(float(g("baths") or 0)),source=s["name"],sourceUrl=url,status=st,missing=0,lastSeen=today)
        by[i]=n
    for x in by.values():
        if x.get("source")==s["name"] and x["id"] not in seen and not x.get("manual"):
            x["missing"]=x.get("missing",0)+1
            if x["missing"]>=MAX_MISSING:x["status"]="removed"
json.dump(list(by.values()),open("data/listings.json","w",encoding="utf-8"),indent=1,ensure_ascii=False)
print("total",len(by))
