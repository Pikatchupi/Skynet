#!/usr/bin/env python3
"""C3: frozen end-to-end route replay, one real combined generation.

The previous local complete decision is reconstructed from the user's saved
trace; the raw model output was not archived. Do not count it as a new model
test. All actual local/web evidence and the planner result are archived.
"""
import argparse
import hashlib
import json
import re
import runpy
import tempfile
from pathlib import Path

BENCH=Path(__file__).resolve().parent
REPO=Path("/opt/skynet-repo")
REL=Path("rag/agent/skynet-agent-v2/pipeline_wrapper.py")
DEPLOY=Path("/opt/haystack/pipelines/skynet-agent-v2/pipeline_wrapper.py")
EXPECTED="f743e7c70ba8e5d5069ee8dd8dfac0859e898a9e9e8c1742cebb319cdb0323fe"

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay",type=Path,required=True)
    opt=parser.parse_args()
    before=(digest(REPO/REL),digest(DEPLOY),digest(REPO/"rag/agent/benchmark/ar29-web.py"))
    assert before[0]==before[1]==EXPECTED,"Unexpected deployed AR29-A/B baseline"
    out=Path(tempfile.mkdtemp(prefix="skynet-ar29-combined-"))
    print("TRACE:",out,flush=True)
    try:
        def load(suffix):
            return json.loads((opt.replay/("AUTO-DATAPUMP-"+suffix+".json")).read_text(encoding="utf-8"))
        old=load("answer")
        local=load("local-01")
        data=load("web-01")
        baseline=load("web-passages-01")
        parsed=load("plan-structured-plan")
        question=old["question"]
        wrapper=BENCH.parent/"skynet-agent-v2/pipeline_wrapper.py"
        ns={"__name__":"ar29_combined_probe","__file__":str(wrapper)}
        exec(compile(wrapper.read_text(encoding="utf-8"),str(wrapper),"exec"),ns)
        ns["BENCH"]=BENCH
        agent=object.__new__(ns["PipelineWrapper"])
        agent.setup()
        contract=runpy.run_path(str(BENCH/"ar28-contract.py"))
        anchors=agent.a["R"]["anchors"]
        plan,clarification=contract["normalize"](parsed,set(anchors(question)),anchors)
        plan=agent.a["constrain_plan"](plan,question)
        assert plan==local["plan"] and len(plan)==1 and not clarification
        goal=plan[0]
        scope=agent.web["scope_for"](goal.get("product_key"),goal["version"],goal["query"])
        assert scope==data["scope"]
        assert data["query"]=="site:"+scope["host"]+scope["prefix"]+" "+goal["query"]
        assert all(agent.web["admitted_url"](p["url"],scope)==p["url"] and p["scope"]==scope["label"] for p in data["pages"])

        base=agent.web_passages(data["pages"],goal["query"])
        assert base==baseline,"Baseline passage replay differs"
        updated=ns["protect_document_sections"](data["pages"],goal["query"],base)
        def direct(passages):
            return [p["id"] for p in passages
                    if re.search(r"(?m)^#{1,6}\s+(?:\d+(?:\.\d+)*\s+)?"+chr(96)+r"?TABLES"+chr(96)+r"?\s*$",p["text"])
                    and re.search(r"(?i)\bTABLES\s*=",p["text"])]
        print("BASE DIRECT DEFINITION:",direct(base),flush=True)
        print("CANDIDATE DIRECT DEFINITION:",direct(updated),flush=True)
        for p in updated:
            print("\nPASSAGE",p["id"],flush=True)
            print(p["text"],flush=True)
        assert not direct(base) and direct(updated),"Direct TABLES section/syntax not recovered; stop before generation"
        assert len(updated)<=4
        print("PASS: direct section recovered within unchanged four-passage budget",flush=True)

        # Original local output is available in the previous acceptance
        # report. The complete flag is known from the original journal.
        # Recover only the exact cited IDs, not imagined evidence.
        marker="Las referencias corresponden a versiones distintas. Sin una versión concreta no puedo confirmar la aplicabilidad conjunta de esta información."
        local_text=old["answer"].split(marker,1)[1].split("Fuentes locales suministradas",1)[0].strip()
        local_source_block=old["answer"].split("Fuentes locales suministradas",1)[1].split("**Ampliación automática",1)[0]
        cited=[]
        for key,source in local["catalog"].items():
            line=f"- {source['file']}, páginas físicas {source['pages']}, {source['product']} {source['version']}"
            if line in local_source_block:
                cited.append(key)
        assert local_text and len(cited)>=2
        assert len({local["catalog"][k]["version"] for k in cited})>1
        counts={"planner_model_calls":0,"live_local_calls":0,"live_web_calls":0,"frozen_plan":0,"frozen_local":0,"frozen_web":0,"local_generation_replay":0,"combined_generation":0}
        def dump(name,value):
            (out/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding="utf-8")
        def frozen_plan(contextual,save,**kwargs):
            counts["frozen_plan"]+=1
            assert kwargs["explicit_user_text"]==question
            save("metrics.json",{"replayed":True,"model_calls":0,"seconds":0})
            return contract["normalize"](parsed,set(anchors(question)),anchors)
        def frozen_retrieve(goals):
            counts["frozen_local"]+=1
            assert goals==plan
            return {},{}
        def frozen_prepare(goals,raw,**kwargs):
            assert goals==plan
            return local["status"],local["windows"],local["catalog"]
        def frozen_web(g):
            counts["frozen_web"]+=1
            assert g==goal
            return {**data,"seconds":0.0}
        call=agent.c["call"]
        def traced_call(path,payload):
            if path!="/v1/chat/completions":
                return call(path,payload)
            contract_schema=payload.get("response_format",{}).get("json_schema",{})
            name=contract_schema.get("name")
            if name=="local_answer":
                counts["local_generation_replay"]+=1
                ids=contract_schema["schema"]["properties"]["source_ids"]["items"]["enum"]
                assert all(k in ids for k in cited), (ids,cited)
                result={"decision":"complete","answer":local_text,"source_ids":cited}
                print("REPLAY: original local complete decision reconstructed from archived answer and citations",flush=True)
                return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps(result,ensure_ascii=False)}}]}
            assert name=="combined_answer","Unexpected generation "+str(name)
            counts["combined_generation"]+=1
            body=json.loads(payload["messages"][-1]["content"])
            assert body["local_evidence"] and body["web_evidence"]==updated
            dump("combined-prompt.json",payload)
            response=call(path,payload)
            dump("combined-response.json",response)
            return response
        agent.planner["make_plan"]=frozen_plan
        agent.m["retrieve"]=frozen_retrieve
        agent.a["prepare"]=frozen_prepare
        agent.fetch_web=frozen_web
        agent.c["call"]=traced_call
        parts=[]
        print("\n========== COMBINED ANSWER ==========",flush=True)
        for piece in agent.stream_answer([{"role":"user","content":question}]):
            parts.append(piece)
            print(piece,end="",flush=True)
        answer="".join(parts)
        dump("answer.json",{"answer":answer,"counts":counts})
        print("\nCOUNTS:",json.dumps(counts),flush=True)
        assert counts["frozen_plan"]==counts["frozen_local"]==counts["frozen_web"]==counts["local_generation_replay"]==counts["combined_generation"]==1
        assert "Respuesta local parcial" not in answer and "Ampliación automática" in answer and "Fuentes web consultadas" in answer
        result=json.loads(json.loads((out/"combined-response.json").read_text())["choices"][0]["message"]["content"])
        assert result["decision"]=="complete"
        assert re.search(r"(?i)\bTABLES\s*=",result["answer"])
        assert any(k in direct(updated) for k in result["source_ids"])
        print("PASS: one combined answer, direct documented syntax and source; review actual content manually",flush=True)
        print("RESULTS:",out,flush=True)
    finally:
        assert before==(digest(REPO/REL),digest(DEPLOY),digest(REPO/"rag/agent/benchmark/ar29-web.py"))
        print("CHECKOUT AND DEPLOYMENT INTACT",flush=True)

if __name__=="__main__":
    main()
