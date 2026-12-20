#!/usr/bin/env python3
# SKY-BRANDING02 VFI pilot runner (CT261, stdlib only) — RIFE/FILM nativos ComfyUI, CPU mode.
# 3 gaps x 2 modelos; multiplier=2 (1 frame intermedio por gap). Mide tiempos y verdicts.
import json, time, urllib.request, urllib.error, os, sys

URL = "http://127.0.0.1:8188"
BASE = "/root/sky-branding02-vfi"
INPUT_SUB = "sky-branding02-vfi"
GAPS = [("f01", "f02", "g01_02"), ("f05", "f06", "g05_06"), ("f09", "f10", "g09_10")]
MODELS = [("rife_v4.26.safetensors", "RIFE"), ("film_net_fp16.safetensors", "FILM")]

def post(path, payload):
    req = urllib.request.Request(URL + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())

def get(path):
    with urllib.request.urlopen(URL + path, timeout=10) as r:
        return json.loads(r.read().decode())

def build_wf(img1, img2, model_file, prefix):
    return {
        "1": {"class_type": "LoadImage", "inputs": {"image": f"{INPUT_SUB}/{img1}.png"}},
        "2": {"class_type": "LoadImage", "inputs": {"image": f"{INPUT_SUB}/{img2}.png"}},
        "3": {"class_type": "ImageBatch", "inputs": {"image1": ["1", 0], "image2": ["2", 0]}},
        "4": {"class_type": "FrameInterpolationModelLoader", "inputs": {"model_name": model_file}},
        "5": {"class_type": "FrameInterpolate",
              "inputs": {"interp_model": ["4", 0], "images": ["3", 0], "multiplier": 2}},
        "6": {"class_type": "SaveImage", "inputs": {"images": ["5", 0], "filename_prefix": prefix}},
    }

results = []
for img1, img2, gap in GAPS:
    for model_file, mname in MODELS:
        prefix = f"VFI_{mname}_{gap}"
        wf = build_wf(img1, img2, model_file, prefix)
        rec = {"gap": gap, "model": mname, "prefix": prefix}
        t0 = time.time()
        try:
            resp = post("/prompt", {"prompt": wf, "client_id": "sky-branding02-vfi"})
            pid = resp.get("prompt_id", "")
            rec["prompt_id"] = pid
        except urllib.error.HTTPError as e:
            body = e.read().decode()[:800]
            rec.update(status="http_error", code=e.code, detail=body)
            results.append(rec); print(json.dumps(rec)); continue
        except Exception as e:
            rec.update(status="post_error", detail=str(e)[:300])
            results.append(rec); print(json.dumps(rec)); continue
        if not pid:
            rec.update(status="no_prompt_id", detail=str(resp)[:400])
            results.append(rec); print(json.dumps(rec)); continue
        status, detail = "timeout", ""
        for _ in range(300):  # hasta 600 s por trabajo
            time.sleep(2)
            try:
                h = get(f"/history/{pid}")
            except Exception:
                continue
            e = (h or {}).get(pid)
            if not e:
                continue
            s = e.get("status") or {}
            if s.get("status_str") == "success" and s.get("completed") is True:
                outs = e.get("outputs") or {}
                files = []
                for o in outs.values():
                    for im in (o.get("images") or []):
                        files.append(im.get("filename", ""))
                rec.update(status="success", seconds=round(time.time() - t0, 2), files=files)
                status = "success"
                break
            if s.get("status_str") == "error":
                msgs = s.get("messages") or []
                rec.update(status="error", seconds=round(time.time() - t0, 2),
                           detail=str(msgs)[:600])
                status = "error"
                break
        if status == "timeout":
            rec.update(status="timeout", seconds=round(time.time() - t0, 2))
        results.append(rec)
        print(json.dumps(rec), flush=True)

with open(f"{BASE}/results.jsonl", "w") as f:
    for r in results:
        f.write(json.dumps(r) + "\n")
ok = sum(1 for r in results if r.get("status") == "success")
print(f"SUMMARY: {ok}/{len(results)} OK")
sys.exit(0 if ok == len(results) else 1)