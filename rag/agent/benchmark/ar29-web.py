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
    if any(LOCAL_ONLY.search(m["content"]) or AUTO_LOCAL.search(m["content"]) for m in history if m["role"]=="user"):
        return "blocked","La conversación exige fuentes locales. Para autorizar una consulta web pública, inicia una conversación nueva sin esa restricción."
    query=current[prefix.end():].strip()
    if not public_query(query):
        return "blocked","Para buscar en Internet, proporciona únicamente una consulta pública breve, sin credenciales, direcciones internas, logs ni datos privados."
    return "web",query

# Automatic external research is intentionally narrower than explicit mode.
# This is a conservative heuristic, not a guarantee of data-loss prevention.
AUTO_PRIVATE=re.compile(r"(?i)\b(?:mi[s]?|my|our|nuestro[s]?|nuestra[s]?|cliente|producci[oó]n|hostname|host\s*[:=]|sid\s*[:=]|schema\s*[:=]|esquema\s*[:=]|usuario\s*[:=]|user\s*[:=]|servidor|server\s*[:=]|log[s]?|traza[s]?|trace|stacktrace|incident[e]?|ticket|chg\d+)\b")
AUTO_LOCAL=re.compile(r"(?i)\b(?:solo|s[oó]lo|[uú]nicamente|exclusivamente)\s+(?:en\s+)?local\b|\b(?:no\s+(?:internet|web)|sin\s+acceso\s+a\s+internet|no\s+busques\s+fuera|no\s+consultes\s+fuentes\s+externas|sin\s+(?:buscar|navegar)(?:\s+(?:en|por))?\s+(?:internet|web)|local\s+only|offline|do\s+not\s+(?:browse|search\s+the\s+web|use\s+the\s+internet)|don.t\s+browse)\b")
AUTO_IDENTIFIER=re.compile(r"(?<![\w$])(?:[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)+|[A-Za-z0-9-]+(?:\.[A-Za-z][A-Za-z0-9-]*){1,})(?![\w$])",re.I)

def automatic_allowed(history,goal,products):
    # No conversation history, attachments or free-form incident diagnostics
    # are eligible for automatic transmission. Explicit mode remains available
    # for a separately stated public topic. Never infer consent from sources.
    if len(history)!=1 or history[0].get("role")!="user":return False,"history"
    q=history[0]["content"]
    if LOCAL_ONLY.search(q) or AUTO_LOCAL.search(q) or re.search(r"(?i)\b(?:documentaci[oó]n|evidencia|fuentes|corpus)\s+(?:oficial(?:es)?\s+)?local(?:es)?\b",q):return False,"local_only"
    if history[0].get("files") or history[0].get("attachments"):return False,"attachments"
    if RECENT.search(q):return False,"time_sensitive_not_supported"
    if goal.get("operation")!="explain":return False,"sql_contract"
    product=goal.get("product_key")
    if len(products)!=1 or product not in products:return False,"product_scope"
    search=goal.get("query","")
    for value in (q,search):
        if not public_query(value) or AUTO_PRIVATE.search(value):return False,"private_or_ambiguous"
        # Block schema-like identifiers and hostnames unless they use a
        # recognized public PostgreSQL/catalog naming convention. This is
        # deliberately restrictive; it does not identify all sensitive data.
        for m in AUTO_IDENTIFIER.finditer(value):
            if not re.fullmatch(r"(?i)(?:pg_[a-z0-9_]+|(?:DBA|ALL|USER)_[A-Z0-9_]+)",m.group()):
                return False,"unclassified_identifier"
    v=goal.get("version","")
    if v and not re.search(r"(?i)(?<![\w.])"+re.escape(v)+r"(?![\w.])",q):return False,"version_not_explicit"
    try:scope_for(product,v,search)
    except ValueError:return False,"unsupported_scope"
    return True,"eligible"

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

def discovery_scope(product,version,query):
    # Reuse the official product/version guard. Community material does not
    # inherit the version or authority of the official reference.
    scope_for(product,version,query)
    return {"host":"dba.stackexchange.com","prefix":"/questions/",
            "label":"DBA Stack Exchange — experiencia no oficial; versión no verificada",
            "requested":version,"reference_only":True,"community":True}

def admitted_url(raw,scope):
    if not isinstance(raw,str) or len(raw)>2048:return None
    try:
        u=urlsplit(raw)
        if (u.scheme!="https" or u.hostname!=scope["host"] or u.port not in (None,443)
            or u.username or u.password or not u.path.startswith(scope["prefix"])):
            return None
        if scope.get("community"):
            if not re.fullmatch(r"/questions/[0-9]+(?:/[A-Za-z0-9_-]+)?/?",u.path):return None
        elif not re.fullmatch(r"/[A-Za-z0-9_./-]+\.(?:html|htm)",u.path) or ".." in u.path.split("/"):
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

def retrieve(product,version,query,kind='official'):
    if kind=="community":
        # Provider authorization is not established for chatbot development.
        # Do not search, fetch HTML or call its API from this reader.
        raise ValueError("community_provider_not_authorized")
    import requests
    import trafilatura
    if not public_query(query):raise ValueError("private_or_invalid_query")
    if kind not in ("official","community"):raise ValueError("invalid_source_kind")
    scope=discovery_scope(product,version,query) if kind=="community" else scope_for(product,version,query)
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
            stage="http"
            try:
                with session.get(url,timeout=(4,8),allow_redirects=False,stream=True) as resp:
                    if resp.status_code!=200 or "text/html" not in resp.headers.get("Content-Type","").lower():
                        raise ValueError("non_html_or_http_"+str(resp.status_code))
                    stage="body"
                    html=read_limited(resp,5*1024*1024,10)
                stage="extract"
                text=trafilatura.extract(html,url=url,output_format="markdown",
                    include_comments=False,include_tables=True,include_links=False,
                    include_images=False,with_metadata=False)
                if not text or len(text.strip())<150 or len(text)>800000:
                    raise ValueError("empty_or_oversized_extraction")
                stage="deduplicate"
                digest=hashlib.sha256(html).hexdigest()
                if any(p["sha256"]==digest for p in pages):continue
                pages.append({"id":("C" if kind=="community" else "W")+str(len(pages)+1),"url":url,"scope":scope["label"],
                    "sha256":digest,"retrieved_at":datetime.now(timezone.utc).isoformat(),"text":text})
            except Exception as exc:
                detail=str(exc) if isinstance(exc,ValueError) else ""
                # Emit only controlled error codes, never an exception's raw
                # text, response body, headers, credentials or other data.
                if not re.fullmatch(r"non_html_or_http_[0-9]{3}|body_budget|empty_or_oversized_extraction",detail):
                    detail=""
                errors.append({"url":url,"error":type(exc).__name__,"stage":stage,"detail":detail})
        return {"scope":scope,"query":search,"pages":pages,"candidate_count":len(candidates),
                "errors":errors,"seconds":round(time.monotonic()-started,3)}

def main():
    # Only a small JSON request on stdin; no shell, arbitrary URL, history,
    # credentials or command execution. Raw HTML never leaves this process.
    try:
        d=json.loads(sys.stdin.read(10000))
        result=retrieve(d["product"],d["version"],d["query"],d.get("kind","official"))
        print(json.dumps(result,ensure_ascii=False))
    except Exception as exc:
        print(json.dumps({"error":type(exc).__name__,"detail":str(exc) if isinstance(exc,ValueError) else ""}))
        sys.exit(1)

if __name__=="__main__":
    main()
