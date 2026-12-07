#!/usr/bin/env python3
"""Read-only exact-token acceptance probe. No deployment, no inference."""
import json,re,time
from pathlib import Path
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack_integrations.components.retrievers.opensearch import OpenSearchBM25Retriever
from haystack.components.retrievers import SentenceWindowRetriever
IDX="skynet-hs-multi-lexical-v1"
store=OpenSearchDocumentStore(hosts="http://127.0.0.1:9200",index=IDX,embedding_dim=1024,use_ssl=False,verify_certs=False,create_index=False)
bm=OpenSearchBM25Retriever(document_store=store,top_k=10)
win=SentenceWindowRetriever(document_store=store,window_size=1)
before=store.count_documents()
cases=[("ORA","ORA-01552","Oracle 19c ORA-01552: causa y acción oficial"),("VIEW","V$ROLLSTAT","Oracle 19c V$ROLLSTAT: descripción y columnas"),("PARAM","UNDO_RETENTION","Oracle 19c UNDO_RETENTION: significado y límites"),("NEG","ORA-99999","Oracle 19c ORA-99999: causa y acción oficial")]
scope={"operator":"AND","conditions":[{"field":"meta.product","operator":"==","value":"oracle-db"},{"field":"meta.version","operator":"==","value":"19c"}]}
report=[]
for name,anchor,q in cases:
    t=time.perf_counter()
    # Mandatory exact token, with normal query scoring only within matching documents.
    custom={"query":{"bool":{"must":[{"term":{"content.technical":anchor.lower()}}],"filter":"$filters","should":[{"match":{"content":{"query":"$query","analyzer":"skynet_standard_es"}}}]}}}
    docs=bm.run(query=q,filters=scope,custom_query=custom)["documents"]
    selected=[]
    for d in docs:
        assert d.meta.get("product")=="oracle-db" and d.meta.get("version")=="19c"
        literal=re.search(r"(?<![\w.$/@-])"+re.escape(anchor)+r"(?![\w.$/@-])",d.content or "",re.I)
        assert literal is not None,("Unexpected token boundary",d.id)
        ws=win.run(retrieved_documents=[d])["context_windows"]
        assert len(ws)==1
        text=ws[0]
        pos=literal.start()
        selected.append({"id":d.id,"meta":d.meta,"score":d.score,"content":d.content,"window":text})
        print("HIT",json.dumps({"case":name,"rank":len(selected),"file":d.meta.get("file_name"),"page":d.meta.get("page_number"),"sample":d.content[max(0,pos-60):pos+350]},ensure_ascii=False),flush=True)
    print("CASE",json.dumps({"id":name,"hits":len(docs),"ms":round((time.perf_counter()-t)*1000,2)},ensure_ascii=False),flush=True)
    report.append({"case":name,"query":q,"anchor":anchor,"hits":selected})
assert store.count_documents()==before
out=Path("/opt/haystack/benchmark/results/exact-native-preflight-v1.json")
out.write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str)+"\n")
out.chmod(0o600)
print("FINAL",json.dumps({"index":IDX,"count":before,"evidence":str(out),"deployed":False,"llm_called":False}),flush=True)
