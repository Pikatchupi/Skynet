#!/usr/bin/env python3
"""Read-only inventory of existing PDF structure and native embedder capabilities."""
import collections,inspect,json,time
from pathlib import Path
from importlib.metadata import version
from pypdf import PdfReader
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPIDocumentEmbedder
from haystack.components.preprocessors import DocumentSplitter
ROOT=Path("/opt/haystack")
def emit(k,v):print(k,json.dumps(v,ensure_ascii=False,default=str),flush=True)
def main():
    start=time.monotonic()
    emit("VERSIONS",{p:version(p) for p in ["pypdf","haystack-ai","huggingface-api-haystack"]})
    emit("EMBEDDER_SIGNATURE",str(inspect.signature(HuggingFaceAPIDocumentEmbedder.__init__)))
    emit("SPLITTER_SIGNATURE",str(inspect.signature(DocumentSplitter.__init__)))
    rows=[]
    for path in sorted((ROOT/"library").glob("*.pdf")):
        try:
            r=PdfReader(path)
            entries=[]
            def walk(nodes,parents=()):
                previous=parents
                for n in nodes:
                    if isinstance(n,list):
                        walk(n,previous)
                    else:
                        title=str(n.title)
                        previous=parents+(title,)
                        try:
                            p=r.get_destination_page_number(n)
                            page=p+1 if p is not None and p>=0 else None
                        except Exception:
                            page=None
                        entries.append({"page":page,"depth":len(previous),"path":list(previous)})
            walk(r.outline)
            good=[e for e in entries if e["page"] is not None and e["page"]<=len(r.pages)]
            counts=collections.Counter(e["page"] for e in good)
            row={"file":path.name,"pages":len(r.pages),"title":str(r.metadata.title or "") if r.metadata else "","bookmarks":len(entries),"valid":len(good),"depth":max((e["depth"] for e in good),default=0),"distinct_pages":len(counts),"multiple_on_page":sum(n>1 for n in counts.values()),"first":min(counts,default=None),"last":max(counts,default=None),"entries":entries}
            rows.append(row)
            emit("PDF",{k:v for k,v in row.items() if k!="entries"}|{"sample":good[:4],"deep_sample":sorted(good,key=lambda e:-e["depth"])[:2]})
        except Exception as exc:
            rows.append({"file":path.name,"error":repr(exc)})
            emit("ERROR",rows[-1])
    out=ROOT/"benchmark/results/document-structure-audit-v1.json"
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n")
    out.chmod(0o600)
    emit("FINAL",{"files":len(rows),"errors":sum("error" in r for r in rows),"with_bookmarks":sum(r.get("valid",0)>0 for r in rows),"pages":sum(r.get("pages",0) for r in rows),"seconds":round(time.monotonic()-start,2),"report":str(out)})
if __name__=="__main__":main()
