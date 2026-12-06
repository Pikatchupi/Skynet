#!/usr/bin/env python3
"""A07-F3: controlled live search for recent official PostgreSQL news.
Fixed official host allowlist, HTTPS, no redirects; not a general SSRF-safe reader.
No LLM or local retrieval. Reuses F2 evidence and records new search/read events.
"""
import json
import hashlib
import re
import runpy
import time
from pathlib import Path
from datetime import datetime, date
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit, urlunsplit
import requests
import trafilatura

ROOT = Path("/opt/haystack/benchmark/results/gemma-searxng-live-v1-20261206-190707-016350")
F2 = ROOT / "A07-F2-local-20261206-193108-918150" / "report.json"
gate = runpy.run_path(str(Path(__file__).with_name("research-gate-v1.py")))["gate"]
previous = json.loads(F2.read_text())
policy = previous["policy"]
events = previous["events"]
evidence = previous["evidence"]
out = ROOT / ("A07-F3-web-" + datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y%m%d-%H%M%S-%f"))
out.mkdir()
session = requests.Session()
session.trust_env = False
session.headers["User-Agent"] = "Skynet-WebReader/0.1"
query = "site:postgresql.org/about/news/ PostgreSQL 18 minor release November December 2026"
assert "search_web" in policy["allowed_tools"]
start = time.perf_counter()
r = session.get("http://192.168.0.168:8080/search",
                params={"q": query, "format": "json"}, timeout=(5, 25), allow_redirects=False)
assert r.status_code == 200
raw = r.json()
(out / "search-raw.json").write_text(json.dumps(raw, indent=2, ensure_ascii=False))
events.append({"tool":"search_web","status":"success","query":query})
print("SEARCH_SECONDS:", round(time.perf_counter()-start,3), "RAW:",len(raw.get("results",[])),flush=True)
candidates = []
seen = set()
for hit in raw.get("results",[]):
    try:
        u = urlsplit(hit.get("url",""))
        if (u.scheme != "https" or u.hostname != "www.postgresql.org"
            or u.port not in (None,443) or u.username or u.password
            or not u.path.startswith("/about/news/")
            or not re.fullmatch(r"/about/news/[a-zA-Z0-9-]+/",u.path)):
            continue
        url = urlunsplit(("https","www.postgresql.org",u.path,"",""))
    except (ValueError,TypeError):
        continue
    if url in seen:
        continue
    seen.add(url)
    candidates.append({"url":url,"title":hit.get("title","")})
(out/"candidates.json").write_text(json.dumps(candidates,indent=2,ensure_ascii=False))
print("OFFICIAL_CANDIDATES:",json.dumps(candidates,ensure_ascii=False),flush=True)
# At most five attempted reads; fixed trusted host only. No private/arbitrary URLs.
pages=[]
for i,item in enumerate(candidates[:5],start=13):
    sid="W"+str(i)
    url=item["url"]
    assert "read_webpage" in policy["allowed_tools"]
    event={"tool":"read_webpage","url":url,"status":"failed","evidence_ids":[]}
    t=time.perf_counter()
    try:
        with session.get(url,timeout=(5,15),allow_redirects=False,stream=True) as resp:
            if resp.status_code!=200 or "text/html" not in resp.headers.get("Content-Type","").lower():
                raise RuntimeError("Unexpected response: "+str(resp.status_code))
            buf=bytearray()
            for chunk in resp.iter_content(65536):
                buf.extend(chunk)
                if len(buf)>5*1024*1024 or time.perf_counter()-t>30:
                    raise RuntimeError("Read budget exceeded")
        html=bytes(buf)
        page=trafilatura.extract(html,url=url,output_format="markdown",with_metadata=True,
                                  include_comments=False,include_tables=True,include_links=True)
        if not page or not page.strip():
            raise RuntimeError("Empty extraction")
        front=page.split("---",2)[1] if page.startswith("---") else ""
        m=re.search(r'^date:\s*["\']?(\d{4}-\d{2}-\d{2})',front,re.MULTILINE)
        published=m.group(1) if m else None
        digest=hashlib.sha256(html).hexdigest()
        (out/(sid+".html")).write_bytes(html)
        (out/(sid+".md")).write_text(page)
        evidence.append({"id":sid,"kind":"webpage","simulated":False,"integrity_ok":True,
                         "content_present":True,"official_domain":True,"publication_date":published})
        event.update(status="success",evidence_ids=[sid])
        pages.append({"id":sid,"url":url,"title":item["title"],"publication_date":published,
                      "retrieved_at":datetime.now(ZoneInfo("Europe/Madrid")).isoformat(),
                      "sha256":digest,"words":len(page.split())})
        print("\nPAGE",sid,published,url,"SECONDS",round(time.perf_counter()-t,3),flush=True)
        print(page[:2400],flush=True)
    except Exception as exc:
        event["error"]=str(exc)
        print("READ_FAILED",sid,str(exc),flush=True)
    events.append(event)
result=gate(policy,events,evidence,[])
report={"policy":policy,"events":events,"evidence":evidence,"pages":pages,
        "decision":result,"local_report":str(F2),
        "limitations":["manual query and policy","fixed official news host/path allowlist, no general SSRF defense",
        "publication date from extractor metadata, requires inspection",
        "recency gate does not establish topical relevance or latest release",
        "local and W1 evidence reused from previous tests"]}
(out/"report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False))
print("\nGATE:",json.dumps(result,indent=2))
print("RESULTS:",out)
print("F3: pending manual review of publication dates and relevance")
