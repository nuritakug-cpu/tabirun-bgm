#!/usr/bin/env python3
"""Read-only Aichi athletics metadata watcher; never publishes athlete personal data."""
import argparse,hashlib,json,re
from collections import defaultdict
from road_races import collect as collect_roads, key as road_key, SEEDS
from datetime import datetime,timedelta,timezone
from pathlib import Path
from urllib.parse import urljoin,urlparse
from urllib.request import Request,urlopen
from bs4 import BeautifulSoup

JST=timezone(timedelta(hours=9))
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"
SOURCES={
 "aichi":"https://www.aichi-rk.jp/01nittei.htm",
 "nagoya":"https://www.aichi-rk.jp/01_01nittei.htm",
 "owari":"https://www.aichi-rk.jp/01_02nittei.htm",
 "nishimikawa":"https://www.aichi-rk.jp/01_03nittei.htm",
}
KINDS=["要項","タイムテーブル","エントリー","注意事項","スタート・受付","結果"]
UA="TOPRUN-PublicScheduleWatcher/1.0 (read-only, six-hour interval)"

def clean(s):
 return re.sub(r"\s+","",str(s or "").replace("\u3000"," "))

def txt(tag):
 return " ".join(tag.stripped_strings)

def uid(*parts):
 return hashlib.sha256("|".join(clean(p) for p in parts).encode()).hexdigest()[:20]

def parse_dates(raw,month,year=2026):
 out=[]
 for m in re.finditer(r"(?<!\d)(?:(\d{1,2})/)?(\d{1,2})\s*[（(]",raw):
  mo,day=int(m.group(1) or month or 0),int(m.group(2))
  try:
   actual_year=year+(1 if mo<=3 else 0)
   v=f"{actual_year:04d}-{mo:02d}-{day:02d}"
   datetime.strptime(v,"%Y-%m-%d")
   if v not in out:out.append(v)
  except ValueError:pass
 return out

def parse(raw,key,url,year=2026):
 soup=BeautifulSoup(raw,"html.parser")
 month=None;out=[];seen={}
 for tr in soup.find_all("tr"):
  # Monthly headings often sit outside the schedule table.
  year_heading=tr.find_previous(string=lambda v: bool(re.fullmatch(r"\s*20\d{2}\s*年\s*",str(v or ""))))
  heading=tr.find_previous(string=lambda v: bool(re.fullmatch(r"\s*(?:1[0-2]|[1-9])\s*月\s*",str(v or ""))))
  if heading:month=int(re.search(r"(1[0-2]|[1-9])\s*月",str(heading)).group(1))
  cells=tr.find_all(["td","th"],recursive=False)
  if len(cells)<3:
   if cells:
    m=re.match(r"\s*(1[0-2]|[1-9])\s*月",txt(tr))
    if m:month=int(m.group(1))
   continue
  if len(cells)<7:continue
  name,place=txt(cells[1]).strip(),txt(cells[2]).strip()
  actual_year = int(re.search(r"20\d{2}",str(year_heading)).group()) - (1 if month and month<=3 else 0) if year_heading else year
  dates=parse_dates(txt(cells[0]),month,actual_year)
  if not name or not place or not dates or len(name)>220 or len(place)>100:continue
  base=uid(key,str(year),name);dup=seen.get(base,0);seen[base]=dup+1
  eid=base if not dup else uid(base,str(dup))
  docs=[]
  for i,cell in enumerate(cells[3:9]):
   kind=KINDS[i]
   for a in cell.find_all("a",href=True):
    href=a.get("href","").strip()
    if not href or href.lower().startswith(("javascript:","mailto:","#")):continue
    link=urljoin(url,href)
    if urlparse(link).scheme not in ("https","http"):continue
    label=txt(a).strip() or (a.find("img") or {}).get("alt") or kind
    doc={"kind":kind,"label":label[:100],"url":link}
    if doc not in docs:docs.append(doc)
  out.append({"id":eid,"name":name,"dates":dates,"venue":place,"source":key,"sourceUrl":url,"documents":docs,"listingState":"active"})
 return out

def fetch(url,limit=4*1024*1024):
 req=Request(url,headers={"User-Agent":UA,"Accept":"text/html,application/pdf,*/*;q=0.5"})
 with urlopen(req,timeout=25) as r:
  chunks=[];size=0
  while True:
   piece=r.read(min(65536,limit+1-size))
   if not piece:break
   size+=len(piece)
   if size>limit:raise ValueError("Size limit exceeded")
   chunks.append(piece)
  return b"".join(chunks)

def diff(current,old,oldhash,hashes,stamp):
 before={v["id"]:v for v in old}
 after={v["id"]:v for v in current}
 changes=[]
 for eid,e in after.items():
  b=before.get(eid)
  if b is not None and e.get("listingState")=="not_found" and b.get("listingState")!="not_found":
   changes.append({"type":"event_not_found","eventId":eid,"name":e["name"],"at":stamp})
  if b is not None and e.get("listingState")=="active" and b.get("listingState")=="not_found":
   changes.append({"type":"event_reappeared","eventId":eid,"name":e["name"],"at":stamp})
  if b is None:
   changes.append({"type":"new_event","eventId":eid,"name":e["name"],"at":stamp})
   continue
  for field in ("name","dates","venue"):
   if e[field]!=b.get(field):
    changes.append({"type":"event_changed","field":field,"eventId":eid,"name":e["name"],"before":b.get(field),"after":e[field],"at":stamp})
  olddocs={(d["kind"],d["url"]):d for d in b.get("documents",[])}
  docs={(d["kind"],d["url"]):d for d in e["documents"]}
  for k in docs.keys()-olddocs.keys():
   changes.append({"type":"document_added","eventId":eid,"name":e["name"],"document":docs[k],"at":stamp})
  for k in olddocs.keys()-docs.keys():
   changes.append({"type":"document_link_removed","eventId":eid,"name":e["name"],"document":olddocs[k],"at":stamp})
  for k in docs.keys()&olddocs.keys():
   url=k[1]
   if oldhash.get(url) and hashes.get(url) and oldhash[url]!=hashes[url]:
    changes.append({"type":"document_replaced","eventId":eid,"name":e["name"],"document":docs[k],"at":stamp})
 for eid,e in before.items():
  if eid not in after:
   changes.append({"type":"event_not_found","eventId":eid,"name":e["name"],"at":stamp})
 return changes

def merge_road_catalog(athletics, roads, old):
 # One edition may appear on several calendars. Require date and name for automatic
 # duplicate merging; preserve distinct races on the same day. Prefer organizer facts.
 official={(e["dates"][0],road_key(e["name"])) for e in athletics if e["dates"]}
 best={}
 def ordered(e):
  return (e.get("verification")!="official", e.get("listingState")=="not_found")
 current=list(roads)
 # During partial coverage, keep old entries but explicitly flag them as not reverified.
 known={(road_key(e["name"]), e["dates"][0], e["venue"]) for e in roads}
 confirmed_editions={(road_key(e["name"]), e["venue"], e["dates"][0][:4]) for e in roads if e["verification"]=="official"}
 for e in old:
  if not e.get("source","").startswith("road_"):
   continue
  nm=road_key(e["name"]); dy=e["dates"][0]; where=e["venue"]
  if (nm,dy,where) not in known and (nm,where,dy[:4]) not in confirmed_editions:
   current.append(dict(e,listingState="not_found"))
 grouped=defaultdict(set)
 for e in current:
  if e.get("verification")=="official" and e.get("listingState")=="active":
   grouped[road_key(e["name"]),e["venue"],e["dates"][0][:4]].add(e["dates"][0])
 for e in sorted(current,key=ordered):
  nm=road_key(e["name"]); day=e["dates"][0]; loc=e["venue"]
  k=(nm,day,loc)
  if k in best or (day,nm) in official:
   continue
  edition=grouped.get((nm,loc,day[:4]),set())
  if e.get("verification")=="candidate" and edition:
   continue
  if len(edition)>1:
   e=dict(e,verification="conflict")
  best[k]=dict(e,id=uid("road",*k))
 return athletics+list(best.values())


def run(output=None, skip_documents=False, pilot=False):
 global DATA
 original=DATA
 DATA=output or original
 now=datetime.now(JST);stamp=now.isoformat(timespec="seconds")
 oldfile=DATA/"aichi_catalog.json"
 baseline=oldfile if oldfile.exists() else original/"aichi_catalog.json"
 old=json.loads(baseline.read_text("utf-8")) if baseline.exists() else {"events":[],"documentHashes":{}}
 events=[];errors=[];status={};ok=set()
 for key,url in SOURCES.items():
  try:
   raw=fetch(url)
   year_hint=re.search(r"(20\d{2})年度",txt(BeautifulSoup(raw,"html.parser")))
   y=int(year_hint.group(1)) if year_hint else now.year
   rows=parse(raw,key,url,year=y)
   if not rows:raise ValueError("No event rows recognized: HTML may have changed")
   events.extend(rows);ok.add(key)
   status[key]={"ok":True,"events":len(rows),"at":stamp}
  except Exception as ex:
   msg=f"{key}: {type(ex).__name__} {str(ex)[:120]}";errors.append(msg)
   status[key]={"ok":False,"message":msg,"at":stamp}
 road, road_status, road_errors=collect_roads(
  now.date(), roots_override={} if pilot else None, seeds=SEEDS[:6] if pilot else SEEDS)
 for k,v in road_status.items():
  status[k]=dict(v,at=stamp)
 errors.extend(road_errors)
 if not ok and not any(r["verification"]=="official" for r in road):
  raise RuntimeError("No official sources recognized. Keep last published data.")
 newids={e["id"] for e in events}
 for e in old.get("events",[]):
  if e.get("source","").startswith("road_"):continue
  if e["source"] not in ok:events.append(e)
  elif e["id"] not in newids:
   missing=dict(e)
   missing["listingState"]="not_found"
   missing["missingSince"]=missing.get("missingSince") or stamp
   events.append(missing)
 events=merge_road_catalog(events,road,old.get("events",[]))
 events.sort(key=lambda e:(e["dates"][0] if e["dates"] else "9999",e["source"],e["name"]))
 hashes=dict(old.get("documentHashes",{}));nbytes=0;checks=0
 for e in ([] if skip_documents else events):
  if not e["dates"] or max(e["dates"])<(now.date()-timedelta(days=40)).isoformat() or min(e["dates"])>(now.date()+timedelta(days=160)).isoformat():continue
  for d in e["documents"]:
   u=d["url"]
   if (urlparse(u).hostname or "") not in ("aichi-rk.jp","www.aichi-rk.jp"):continue
   if checks>=150 or nbytes>=120*1024*1024:
    errors.append("Document check budget exceeded; retry next run");break
   checks+=1
   try:
    blob=fetch(u,12*1024*1024);nbytes+=len(blob)
    hashes[u]=hashlib.sha256(blob).hexdigest()
   except Exception as ex:
    errors.append(f"Document check failed: {u} ({type(ex).__name__})")
 changes=diff(events,old.get("events",[]),old.get("documentHashes",{}),hashes,stamp)
 DATA.mkdir(parents=True,exist_ok=True)
 new={"schemaVersion":1,"checkedAt":stamp,"fiscalYear":now.year-(now.month<4),"sources":SOURCES,"sourceStatus":status,"events":events,"documentHashes":hashes,"errors":errors}
 oldfile.write_text(json.dumps(new,ensure_ascii=False,indent=2)+"\n","utf-8")
 histfile=DATA/"aichi_changes.json"
 history=json.loads(histfile.read_text("utf-8")) if histfile.exists() else {"changes":[]}
 history["checkedAt"]=stamp;history["changes"]=(changes+history["changes"])[:500]
 histfile.write_text(json.dumps(history,ensure_ascii=False,indent=2)+"\n","utf-8")
 print(f"Events: {len(events)}; changes: {len(changes)}; errors: {len(errors)}")

if __name__=="__main__":
 ap=argparse.ArgumentParser()
 ap.add_argument("--output",type=Path)
 ap.add_argument("--skip-documents",action="store_true")
 ap.add_argument("--pilot",action="store_true",help="only a few organizer pages; requires separate output")
 args=ap.parse_args()
 if args.pilot and not args.output:
  ap.error("--pilot requires --output")
 run(args.output,args.skip_documents,args.pilot)
