#!/usr/bin/env python3
"""AR29-A: explicit, bounded public documentation search; never executes commands.

The parent runs this reader in the already installed /opt/skynet-web-venv.
Only fixed official HTTPS documentation hosts/paths, no redirects or links
followed from page content. This is not a general-purpose SSRF-safe browser.
"""
import hashlib
import ipaddress
import json
import re
import socket
import sys
import time
from datetime import datetime, timezone
from urllib.parse import urlsplit, urlunsplit

SEARX="http://192.168.0.168:8080/search"
WEB_PREFIX=re.compile(r"(?i)^\s*(?:web\s*:|(?:busca|buscar|consulta|consultar|investiga|investigar)\s+(?:en\s+)?(?:la\s+)?(?:web|internet)\b\s*[:,]?)\s*")
LOCAL_ONLY=re.compile(r"(?is)\b(?:no\s+(?:uses|utilices|busques|consultes|accedas)\b.{0,60}\b(?:internet|web)|sin\s+(?:usar\s+|consultar\s+|acceder\s+a\s+)?(?:internet|web)|(?:solo|s[oó]lo|[uú]nicamente|exclusivamente)\s+(?:la\s+)?(?:documentaci[oó]n|evidencia|fuentes|corpus)\s+(?:oficial(?:es)?\s+)?local(?:es)?)\b")
SENSITIVE=re.compile(r"(?i)(?:https?://|ssh://|[A-Z0-9._%+-]+@[A-Z0-9.-]+|\b(?:\d{1,3}\.){3}\d{1,3}\b|(?:password|passwd|contrase(?:ñ|n)a|token|secret|api[_ -]?key)\s*[:=]|-----BEGIN |(?:[A-Za-z0-9_-]+\.)+(?:local|lan|internal|intranet)\b|(?:^|\s)/(?:home|etc|opt|usr|var)/|[A-Za-z]:\\)")
RECENT=re.compile(r"(?i)\b(?:[uú]ltim[oa]s?|latest|current version|actualidad|hoy|today|news|release notes|patch|parche|cve|bug|vulnerab\w*|security update|actualizaci[oó]n de seguridad)\b")

def explicit_request(history):
    current=history[-1]["content"]
    prefix=WEB_PREFIX.match(current)
    if not prefix:return "local",current
    if any(LOCAL_ONLY.search(m["content"]) for m in history if m["role"]=="user"):
        return "blocked","La conversación exige fuentes locales. Para autorizar una consulta web pública, inicia una conversación nueva sin esa restricción."
    query=current[prefix.end():].strip()
    if not public_query(query):
        return "blocked","Para buscar en Internet, proporciona únicamente una consulta pública breve, sin credenciales, direcciones internas, logs ni datos privados."
    return "web",query

def public_query(query):
    return isinstance(query,str) and 2<=len(query.strip())<=500 and not any(ch in query for ch in "\r\n\t") and not SENSITIVE.search(query) and not re.search(r"(?i)\b(?:site|inurl|filetype):",query)

def scope_for(product,version,query):
    version=version.strip().lower()
    if RECENT.search(query):
        # Documentation search is not a release/news/security verification tool.
        raise ValueError("time_sensitive_not_supported")
    if product=="oracle-db":
        choices={
          "19c":("docs.oracle.com","/en/database/oracle/oracle-database/19/","Oracle Database 19c"),
          "12.2":("docs.oracle.com","/en/database/oracle/oracle-database/12.2/","Oracle Database 12.2"),
          "11.2":("docs.oracle.com","/cd/E11882_01/","Oracle Database 11g Release 2"),
        }
        key={"19":"19c","12c":"12.2","12":"12.2","11g":"11.2","11":"11.2"}.get(version,version) or "19c"
        if key not in choices:raise ValueError("web_version_not_supported")
        host,prefix,label=choices[key]
        return {"host":host,"prefix":prefix,"label":label,"requested":version,
                "reference_only":not version or version!=key}
    if product=="postgresql":
        major=version.split(".")[0] if version else "18"
        if major not in {"14","15","16","17","18"}:raise ValueError("web_version_not_supported")
        if version and not re.fullmatch(r"\d+(?:\.\d+)?",version):raise ValueError("web_version_not_supported")
        return {"host":"www.postgresql.org","prefix":"/docs/"+major+"/","label":"PostgreSQL "+major+" (rama mayor)",
                "requested":version,"reference_only":not version or "." in version}
    raise ValueError("web_product_not_supported")

def admitted_url(raw,scope):
    if not isinstance(raw,str) or len(raw)>2048:return None
    try:
        u=urlsplit(raw)
        if (u.scheme!="https" or u.hostname!=scope["host"] or u.port not in (None,443)
            or u.username or u.password or not u.path.startswith(scope["prefix"])):
            return None
        if not re.fullmatch(r"/[A-Za-z0-9_./-]+\.(?:html|htm)",u.path) or ".." in u.path.split("/"):
            return None
        return urlunsplit(("https",scope["host"],u.path,"",""))
    except (ValueError,TypeError):
        return None

def public_dns(host):
    addresses={item[4][0] for item in socket.getaddrinfo(host,443,type=socket.SOCK_STREAM)}
    if not addresses or any(not ipaddress.ip_address(a).is_global for a in addresses):
        raise ValueError("nonpublic_dns")
    # Fixed allowlist + public DNS check; DNS is resolved again by requests.
    # Do not claim protection against DNS rebinding or arbitrary URL input.

def read_limited(response,limit,seconds):
    start=time.monotonic()
    data=bytearray()
    for chunk in response.iter_content(65536):
        data.extend(chunk)
        if len(data)>limit or time.monotonic()-start>seconds:
            raise ValueError("body_budget")
    return bytes(data)

def retrieve(product,version,query):
    import requests
    import trafilatura
    if not public_query(query):raise ValueError("private_or_invalid_query")
    scope=scope_for(product,version,query)
    site="site:"+scope["host"]+scope["prefix"]
    search=site+" "+query
    started=time.monotonic()
    with requests.Session() as session:
        session.trust_env=False
        session.headers["User-Agent"]="Skynet-WebReader/0.1"
        with session.get(SEARX,params={"q":search,"format":"json"},timeout=(5,15),allow_redirects=False,stream=True) as resp:
            if resp.status_code!=200:raise ValueError("search_http_"+str(resp.status_code))
            hits=json.loads(read_limited(resp,2*1024*1024,15)).get("results",[])
        candidates=[]
        for hit in hits[:60]:
            url=admitted_url(hit.get("url"),scope)
            if url and url not in candidates:candidates.append(url)
        pages=[]
        errors=[]
        public_dns(scope["host"])
        for url in candidates[:4]:
            if len(pages)>=3 or time.monotonic()-started>35:break
            try:
                with session.get(url,timeout=(4,8),allow_redirects=False,stream=True) as resp:
                    if resp.status_code!=200 or "text/html" not in resp.headers.get("Content-Type","").lower():
                        raise ValueError("non_html_or_http_"+str(resp.status_code))
                    html=read_limited(resp,5*1024*1024,10)
                text=trafilatura.extract(html,url=url,output_format="markdown",
                    include_comments=False,include_tables=True,include_links=False,
                    include_images=False,with_metadata=False)
                if not text or len(text.strip())<150 or len(text)>800000:
                    raise ValueError("empty_or_oversized_extraction")
                digest=hashlib.sha256(html).hexdigest()
                if any(p["sha256"]==digest for p in pages):continue
                pages.append({"id":"W"+str(len(pages)+1),"url":url,"scope":scope["label"],
                    "sha256":digest,"retrieved_at":datetime.now(timezone.utc).isoformat(),"text":text})
            except Exception as exc:
                errors.append({"url":url,"error":type(exc).__name__})
        return {"scope":scope,"query":search,"pages":pages,"candidate_count":len(candidates),
                "errors":errors,"seconds":round(time.monotonic()-started,3)}

def main():
    # Only a small JSON request on stdin; no shell, arbitrary URL, history,
    # credentials or command execution. Raw HTML never leaves this process.
    try:
        d=json.loads(sys.stdin.read(10000))
        result=retrieve(d["product"],d["version"],d["query"])
        print(json.dumps(result,ensure_ascii=False))
    except Exception as exc:
        print(json.dumps({"error":type(exc).__name__,"detail":str(exc) if isinstance(exc,ValueError) else ""}))
        sys.exit(1)

if __name__=="__main__":
    main()
