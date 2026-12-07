#!/usr/bin/env python3
"""Broad paired retrieval smoke test. No LLM, deployment, or index writes.
Expected scope and exact tokens are test annotations, not an automatic router.
Lexical coverage is a screening proxy, not a semantic correctness score.
"""
import copy,json,time,re,datetime
from pathlib import Path
from haystack.components.joiners import DocumentJoiner
from haystack.components.retrievers import SentenceWindowRetriever
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack_integrations.components.retrievers.opensearch import OpenSearchBM25Retriever,OpenSearchEmbeddingRetriever
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPITextEmbedder
SRC="skynet-hs-multi-cosine-v1"
DST="skynet-hs-multi-lexical-v1"
ROOT=Path("/opt/haystack/benchmark/results")
# question | explicit product filter (blank = global) | explicit version | expected product | lexical evidence clues | exact token, if primary lookup
DATA="""¿Qué es una standby física y para qué sirve?|||oracle-db|physical standby;redo apply|
Oracle 19c cómo funciona fast-start failover|oracle-db|19c|oracle-db|fast-start failover;observer|
What is a Data Guard far sync instance?|||oracle-db|far sync;redo|
Oracle 12.2 diferencia entre switchover y failover|oracle-db|12.2|oracle-db|switchover;failover|
RMAN backup incremental level 0 vs level 1|||oracle-db|level 0;level 1|
Oracle 19c RMAN-06059 expected archived log not found|oracle-db|19c|oracle-db|rman-06059|RMAN-06059
Oracle 11.2 recovery catalog para qué sirve|oracle-db|11.2|oracle-db|recovery catalog|
¿Qué hace CROSSCHECK en RMAN?|||oracle-db|crosscheck;expired|
Oracle 19c V$ASM_DISKGROUP_STAT columnas|oracle-db|19c|oracle-db|v$asm_diskgroup_stat|V$ASM_DISKGROUP_STAT
Qué significa rebalance en ASM|||oracle-db|rebalance;disk group|
Oracle 19c ASM_POWER_LIMIT|oracle-db|19c|oracle-db|asm_power_limit|ASM_POWER_LIMIT
Oracle RAC qué es cache fusion|oracle-db||oracle-db|cache fusion|
Oracle 19c qué hace srvctl status database|oracle-db|19c|oracle-db|srvctl status database|
Oracle 19c ORA-04031|oracle-db|19c|oracle-db|ora-04031|ORA-04031
Oracle 12.2 ORA-01017|oracle-db|12.2|oracle-db|ora-01017|ORA-01017
Oracle 19c ORA-00060 deadlock detected|oracle-db|19c|oracle-db|ora-00060|ORA-00060
Oracle 19c ORA-00257 archiver error|oracle-db|19c|oracle-db|ora-00257|ORA-00257
Oracle 19c ORA-01555 snapshot too old|oracle-db|19c|oracle-db|ora-01555|ORA-01555
Oracle 19c V$SESSION columnas|oracle-db|19c|oracle-db|v$session|V$SESSION
Oracle 11.2 V$INSTANCE|oracle-db|11.2|oracle-db|v$instance|V$INSTANCE
Oracle 19c DBA_DATA_FILES|oracle-db|19c|oracle-db|dba_data_files|DBA_DATA_FILES
Oracle 19c DB_RECOVERY_FILE_DEST_SIZE|oracle-db|19c|oracle-db|db_recovery_file_dest_size|DB_RECOVERY_FILE_DEST_SIZE
Oracle 12.2 SGA_TARGET|oracle-db|12.2|oracle-db|sga_target|SGA_TARGET
Oracle 19c qué significa adaptive cursor sharing|oracle-db|19c|oracle-db|adaptive cursor sharing|
Para qué sirve un plan de ejecución en Oracle|oracle-db||oracle-db|execution plan|
Oracle 19c DBMS_XPLAN DISPLAY_CURSOR|oracle-db|19c|oracle-db|dbms_xplan;display_cursor|
Oracle 19c qué es un PDB|oracle-db|19c|oracle-db|pluggable database|
Oracle 19c V$PDBS|oracle-db|19c|oracle-db|v$pdbs|V$PDBS
¿Cómo funciona el WAL?|||postgresql|write-ahead log;wal|
PostgreSQL 18.7 checkpoint_timeout|postgresql|18.7|postgresql|checkpoint_timeout|checkpoint_timeout
PostgreSQL 16.16 max_wal_size|postgresql|16.16|postgresql|max_wal_size|max_wal_size
PostgreSQL 15.20 pg_stat_replication|postgresql|15.20|postgresql|pg_stat_replication|pg_stat_replication
PostgreSQL 17.12 pg_replication_slots|postgresql|17.12|postgresql|pg_replication_slots|pg_replication_slots
PostgreSQL 14.25 shared_buffers|postgresql|14.25|postgresql|shared_buffers|shared_buffers
¿Qué es un replication slot?|||postgresql|replication slot|
Cómo funciona la replicación lógica|||postgresql|logical replication|
PostgreSQL qué diferencia hay entre GIN y GiST|postgresql||postgresql|gin;gist|
PostgreSQL 18.7 índice BRIN para qué sirve|postgresql|18.7|postgresql|brin;block range|
PostgreSQL 16.16 explain analyze buffers|postgresql|16.16|postgresql|explain;buffers|
PostgreSQL 18.7 pg_stat_io|postgresql|18.7|postgresql|pg_stat_io|pg_stat_io
PostgreSQL 17.12 pg_locks|postgresql|17.12|postgresql|pg_locks|pg_locks
PostgreSQL 15.20 deadlock_timeout|postgresql|15.20|postgresql|deadlock_timeout|deadlock_timeout
PostgreSQL 16.16 autovacuum_freeze_max_age|postgresql|16.16|postgresql|autovacuum_freeze_max_age|autovacuum_freeze_max_age
PostgreSQL 18.7 qué significa transaction ID wraparound|postgresql|18.7|postgresql|wraparound|
Qué hace pg_basebackup|||postgresql|pg_basebackup|pg_basebackup
PostgreSQL 14.25 archive_command|postgresql|14.25|postgresql|archive_command|archive_command
PostgreSQL 18.7 SQLSTATE 23505 unique violation|postgresql|18.7|postgresql|23505;unique_violation|
PostgreSQL 18.7 cómo funciona row level security|postgresql|18.7|postgresql|row security;policy|
Qué es MVCC en PostgreSQL|postgresql||postgresql|mvcc;multiversion|
PostgreSQL 18.7 diferencia entre streaming replication síncrona y asíncrona|postgresql|18.7|postgresql|synchronous;asynchronous|
¿Qué hace zpool scrub?|||solaris|scrub|
Cómo funcionan las snapshots de ZFS|||solaris|snapshot|
ZFS mirror vs raidz|||solaris|mirror;raid-z|
Solaris 11.3 cómo reemplazar un disco de un pool|solaris|11.3|solaris|zpool replace|
Solaris 11.3 zfs send y zfs receive|solaris|11.3|solaris|zfs send;zfs receive|
¿Qué es una zona no global?|||solaris|non-global zone|
Solaris 11.3 zoneadm list|solaris|11.3|solaris|zoneadm list|
Solaris 11.3 zonecfg|solaris|11.3|solaris|zonecfg|
Qué significa maintenance en SMF|||solaris|maintenance;service|
Solaris 11.3 svcadm clear|solaris|11.3|solaris|svcadm clear|
Solaris 11.3 svcs -xv|solaris|11.3|solaris|svcs -xv|
Solaris 11.3 cómo ver enlaces de red con dladm|solaris|11.3|solaris|dladm|
Solaris 11.3 ipadm show-addr|solaris|11.3|solaris|ipadm show-addr|
Solaris 11.3 cómo diagnosticar uso de CPU con prstat|solaris|11.3|solaris|prstat|
Solaris 11.3 qué es un boot environment|solaris|11.3|solaris|boot environment|
Solaris 11.3 cómo funciona IPMP|solaris|11.3|solaris|ipmp|
Solaris 11.3 zfs quota vs reservation|solaris|11.3|solaris|quota;reservation|
Qué es un proxy service en Oracle Service Bus|||oracle-fmw|proxy service|
Diferencia entre business service y proxy service en OSB|||oracle-fmw|business service;proxy service|
Oracle Service Bus cómo funciona message routing|||oracle-fmw|routing|
OSB cómo funciona un pipeline de mensajes|||oracle-fmw|pipeline|
Oracle Service Bus qué es un service account|||oracle-fmw|service account|
Cómo se gestionan errores en un pipeline de OSB|||oracle-fmw|error handler|
Oracle Service Bus qué es un transport|||oracle-fmw|transport|
Qué hace WLST connect|||oracle-fmw|connect;wlst|
WLST cómo navegar por MBeans|||oracle-fmw|mbean;wlst|
Oracle Fusion Middleware 12.2.1.3.0 qué es un dominio|oracle-fmw|12.2.1.3.0|oracle-fmw|domain|
Oracle Fusion Middleware 12.2.1.3.0 qué es un managed server|oracle-fmw|12.2.1.3.0|oracle-fmw|managed server|
OSB cómo exportar una configuración|||oracle-fmw|export;configuration|
Oracle Service Bus qué es message tracing|||oracle-fmw|message tracing|
Oracle 19c ORA-99999|oracle-db|19c|oracle-db||ORA-99999
Oracle 19c V$SKYNET_FAKE_2026|oracle-db|19c|oracle-db||V$SKYNET_FAKE_2026
PostgreSQL 18.7 pg_skynet_fake_2026|postgresql|18.7|postgresql||pg_skynet_fake_2026
SAP PA0007-ZTERF|||||PA0007-ZTERF
SAP rdisp/wp_no_dia|||||rdisp/wp_no_dia
Cómo configurar LVM RAID1 en Linux||||lvm;raid1|
Qué significa CVE-2099-999999|||||CVE-2099-999999
¿Cómo hago una tortilla de patatas?|||||
Comparar ZFS y LVM||||zfs;lvm|
Comparar replicación física de Oracle y PostgreSQL||||physical standby;streaming replication|
Oracle 19c ORA-01552|oracle-db|19c|oracle-db|ora-01552|ORA-01552
Oracle 19c V$ROLLSTAT|oracle-db|19c|oracle-db|v$rollstat|V$ROLLSTAT
¿Qué es ZFS y cómo funciona?|||solaris|zfs;storage pool|
Oracle 19c UNDO_RETENTION|oracle-db|19c|oracle-db|undo_retention|UNDO_RETENTION
PostgreSQL 18.7 VACUUM vs VACUUM FULL|postgresql|18.7|postgresql|vacuum full;lock|
"""
def emit(tag,x): print(tag,json.dumps(x,ensure_ascii=False,default=str),flush=True)
def filt(p,v):
    cond=[{"field":"meta."+k,"operator":"==","value":x} for k,x in (("product",p),("version",v)) if x]
    return {"operator":"AND","conditions":cond} if cond else None
def custom(f,anchor=None):
    q={"must":[{"match":{"content":{"query":"$query","analyzer":"skynet_standard_es"}}}]}
    if anchor:
        q={"must":[{"term":{"content.technical":anchor.lower()}}],"should":[{"match":{"content":{"query":"$query","analyzer":"skynet_standard_es"}}}]}
    if f:q["filter"]="$filters"
    return {"query":{"bool":q}}
def main():
    stores={i:OpenSearchDocumentStore(hosts="http://127.0.0.1:9200",index=i,embedding_dim=1024,use_ssl=False,verify_certs=False,create_index=False) for i in (SRC,DST)}
    counts={i:s.count_documents() for i,s in stores.items()}
    assert counts=={SRC:51810,DST:51810}
    bm={i:OpenSearchBM25Retriever(document_store=s,top_k=10) for i,s in stores.items()}
    vec=OpenSearchEmbeddingRetriever(document_store=stores[DST],top_k=10,efficient_filtering=True)
    emb=HuggingFaceAPITextEmbedder(api_type="text_embeddings_inference",api_params={"url":"http://192.168.0.171:6381"},token=None,truncate=False)
    win=SentenceWindowRetriever(document_store=stores[DST],window_size=1)
    join=DocumentJoiner(join_mode="reciprocal_rank_fusion",top_k=6)
    report={"counts":counts,"cases":[],"limitations":"Manual explicit scope and primary-anchor labels; same candidate-index vector branch for paired comparison; clue coverage is not semantic correctness; negatives are corpus hypotheses; no conversational routing."}
    summary={p:{"cases":0,"all_clues":0,"clue_cases":0,"expected_product_top1":0,"product_cases":0,"exact_present":0,"exact_cases":0,"ms":[]} for p in ("BASE","STOP","CANDIDATE")}
    started=time.perf_counter()
    for i,line in enumerate(DATA.strip().splitlines(),1):
        q,p,v,expected,clues,anchor=line.split("|")
        f=filt(p,v)
        clue_list=[x.casefold() for x in clues.split(";") if x]
        t=time.perf_counter()
        vectors=vec.run(query_embedding=emb.run(text=q)["embedding"],filters=f)["documents"]
        old=bm[SRC].run(query=q,filters=f)["documents"]
        stop=bm[DST].run(query=q,filters=f,custom_query=custom(f))["documents"]
        exact=bm[DST].run(query=q,filters=f,custom_query=custom(f,anchor))["documents"] if anchor else []
        if anchor:
            pattern=re.compile(r"(?<![\w.$/@-])"+re.escape(anchor)+r"(?![\w.$/@-])",re.I)
            # Native tokenizer allows punctuation at token boundaries when not
            # followed by a word. The independent Python regex is conservative
            # and can disagree (e.g. ORA-04031. at end of a sentence).
            # Record disagreements and exclude unverified hits, rather than
            # aborting the whole diverse screening or silently accepting them.
            rejected=[d for d in exact if not pattern.search(d.content or "")]
            if rejected:
                emit("BOUNDARY_REVIEW",{"id":i,"anchor":anchor,"hits":[{"id":d.id,"file":d.meta.get("file_name"),"page":d.meta.get("page_number"),"samples":[(d.content or "")[max(0,m.start()-45):m.end()+45] for m in re.finditer(re.escape(anchor),d.content or "",re.I)][:5]} for d in rejected]})
            exact=[d for d in exact if pattern.search(d.content or "")]
        base=join.run(documents=[copy.deepcopy(old),copy.deepcopy(vectors)])["documents"]
        clean=join.run(documents=[copy.deepcopy(stop),copy.deepcopy(vectors)])["documents"]
        # Exact-only is tested only for primary identifier lookups, not multipart diagnosis.
        selections={"BASE":base,"STOP":clean,"CANDIDATE":exact[:6] if anchor else clean}
        case={"id":i,"query":q,"filter":f,"expected_product":expected,"clues":clue_list,"anchor":anchor,"profiles":{},"exact_count_capped10":len(exact)}
        cache={}
        brief={}
        for name,docs in selections.items():
            s=time.perf_counter()
            selected=[]
            for d in docs:
                assert not p or d.meta.get("product")==p
                assert not v or d.meta.get("version")==v
                if d.id not in cache:
                    w=win.run(retrieved_documents=[d])["context_windows"]
                    assert len(w)==1
                    cache[d.id]=w[0]
                selected.append({"id":d.id,"meta":d.meta,"score":d.score,"content":d.content,"window":cache[d.id]})
            alltext="\n".join(d["window"] for d in selected).casefold()
            found=[x for x in clue_list if x in alltext]
            top=docs[0].meta.get("product") if docs else None
            literal=bool(anchor and pattern.search(alltext))
            stats=summary[name];stats["cases"]+=1
            if clue_list:stats["clue_cases"]+=1;stats["all_clues"]+=int(len(found)==len(clue_list))
            if expected:stats["product_cases"]+=1;stats["expected_product_top1"]+=int(top==expected)
            if anchor:stats["exact_cases"]+=1;stats["exact_present"]+=int(literal)
            case["profiles"][name]={"selected":selected,"found_clues":found,"exact_present":literal,"top_product":top}
            brief[name]={"clues":len(found),"of":len(clue_list),"top":top,"exact":literal,"n":len(docs),"sources":[[d.meta.get("file_name"),d.meta.get("page_number")] for d in docs[:2]]}
        case["ms"]=round((time.perf_counter()-t)*1000,2)
        report["cases"].append(case)
        emit("CASE",{"id":i,"q":q,"ms":case["ms"],"exact_hits":len(exact),"profiles":brief})
    assert {i:s.count_documents() for i,s in stores.items()}==counts
    report["summary"]=summary
    report["seconds"]=round(time.perf_counter()-started,2)
    ROOT.mkdir(parents=True,exist_ok=True)
    out=ROOT/("broad-retrieval-v1-"+datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S-%f")+".json")
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str)+"\n")
    out.chmod(0o600)
    emit("SUMMARY",summary)
    emit("FINAL",{"cases":len(report["cases"]),"seconds":report["seconds"],"evidence":str(out),"deployed":False,"llm_called":False})
if __name__=="__main__":main()
