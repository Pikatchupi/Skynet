#!/usr/bin/env python3
"""p01 minimal driver: MinerU native llm_aided postprocess, single document.

Reuses an existing conversion ZIP (no GPU on CT255; LLM runs on Basalt).
Phases: (1) cross-page table cell merge, (2) title leveling. Renders and
validates (roundtrip, heading-levels-only, source hash) after each phase.
Usage: postprocess_doc.py <input.zip> <output_dir>
"""
import dataclasses
import hashlib
import json
import os
import re
import sys
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ZIP = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

from docvortex.schema import MiddleJson
from mineru.config import LLMAidedConfig, LLMAidedFeaturesConfig
from mineru.backend.postprocess.llm_aided import apply_llm_aided_postprocess, LLMAidedReport
from mineru.render.markdown import render_markdown

LLM = dict(
    api_key=os.environ["SKYNET_LLM_API_KEY"],
    base_url=os.environ["SKYNET_LLM_BASE_URL"],
    model=os.environ["SKYNET_LLM_MODEL"],
    enable_thinking=False,
    max_concurrency=1,
)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def headings(md: str) -> dict:
    c: dict = {}
    for line in md.splitlines():
        m = re.match(r"^(#{1,9})\s", line)
        if m:
            lvl = len(m.group(1))
            c[lvl] = c.get(lvl, 0) + 1
    return c


def strip_heading_levels(md: str):
    return [re.sub(r"^#{1,9}\s*", "", l) for l in md.splitlines()]


def reload_ok(json_dict) -> bool:
    try:
        MiddleJson.from_dict(json.loads(json.dumps(json_dict)))
        return True
    except Exception as e:
        print("RELOAD_FAIL:", e)
        return False


zip_hash = sha256(ZIP)
with zipfile.ZipFile(ZIP) as z:
    names = z.namelist()
    mj_dict = json.loads(z.read("middle_json.json"))
    zip_md_name = next((n for n in names if n.endswith(".md") and "/" not in n), None)
    zip_md = z.read(zip_md_name).decode("utf-8") if zip_md_name else None

pages = len(mj_dict["pages"])
t_start = time.time()

doc = MiddleJson.from_dict(json.loads(json.dumps(mj_dict)))
baseline_md = render_markdown(doc)
baseline_matches_zip_md = (baseline_md == zip_md) if zip_md is not None else None

# Phase 1: cross-page table cell merge only
rep_cells = LLMAidedReport()
cfg_cells = LLMAidedConfig(**LLM, features=LLMAidedFeaturesConfig(
    title_leveling=False, cross_page_table_cell_merge=True))
t0 = time.time()
apply_llm_aided_postprocess(doc, cfg_cells, report=rep_cells)
merge_seconds = time.time() - t0
merged_md = render_markdown(doc)
merged_json = doc.to_dict(skip_defaults=True)
cells_reload_ok = reload_ok(merged_json)

# Phase 2: title leveling only
rep_titles = LLMAidedReport()
cfg_titles = LLMAidedConfig(**LLM, features=LLMAidedFeaturesConfig(
    title_leveling=True, cross_page_table_cell_merge=False))
t0 = time.time()
apply_llm_aided_postprocess(doc, cfg_titles, report=rep_titles)
title_seconds = time.time() - t0
enhanced_md = render_markdown(doc)
enhanced_json = doc.to_dict(skip_defaults=True)
roundtrip_ok = reload_ok(enhanced_json)

hb, ha = headings(baseline_md), headings(enhanced_md)
merge = dataclasses.asdict(rep_cells.cross_page_table_cell_merge)
titles = dataclasses.asdict(rep_titles.title_leveling)
source_unchanged = sha256(ZIP) == zip_hash
ok = (merge["failed"] == 0 and titles["failed"] == 0
      and roundtrip_ok and cells_reload_ok and source_unchanged)

report = {
    "document": ZIP.stem,
    "generated": datetime.now(timezone.utc).isoformat(),
    "status": "OK" if ok else "REVIEW",
    "pages": pages,
    "merge": merge,
    "titles": titles,
    "merge_seconds": round(merge_seconds, 2),
    "title_seconds": round(title_seconds, 2),
    "headings_before": hb,
    "headings_after": ha,
    "merge_changed": baseline_md != merged_md,
    "title_changed": merged_md != enhanced_md,
    "only_heading_levels_changed": strip_heading_levels(merged_md) == strip_heading_levels(enhanced_md),
    "cells_reload_ok": cells_reload_ok,
    "roundtrip_ok": roundtrip_ok,
    "source_unchanged": source_unchanged,
    "baseline_matches_zip_md": baseline_matches_zip_md,
    "seconds": round(time.time() - t_start, 2),
    "llm": LLM["model"] + "@" + LLM["base_url"],
    "source": {"zip": str(ZIP), "zip_sha256": zip_hash, "zip_md_member": zip_md_name},
}

(OUT / "baseline.md").write_text(baseline_md)
(OUT / "merged.md").write_text(merged_md)
(OUT / "enhanced.md").write_text(enhanced_md)
(OUT / "merged.json").write_text(json.dumps(merged_json, ensure_ascii=False))
(OUT / "enhanced.json").write_text(json.dumps(enhanced_json, ensure_ascii=False))
(OUT / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
print(json.dumps(report, indent=2))
