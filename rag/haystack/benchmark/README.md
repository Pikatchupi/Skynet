# Haystack retrieval benchmark

Run from the read-only deployment clone on CT255:

```bash
cd /opt/skynet-repo
git pull --ff-only
/opt/haystack/venv/bin/python -u rag/haystack/benchmark/hs-mass-screen-v1.py
```

The runner uses the existing Haystack venv and index skynet-hs-multi-v1 (51810 chunks), and TEI GPU at 192.168.0.171:6380 by default. Override with --tei-url and --results when needed. No index writes, package installs or model changes are intended. The dataset is datasets/mass-screen-v1.json (28 development questions + 12 derived synthetic log cases). 300 profiles, 12000 evaluations. Results are saved outside the clone under /opt/haystack/benchmark/results in a timestamped directory. The JSONL and compressed contexts preserve retrieval evidence; summary.json and summary.tsv provide rankings. Do not commit raw logs, document contents, embeddings, secrets or generated result directories.

The metric is provisional substring coverage, not semantic correctness; the synthetic logs are not independent holdout cases. Estimated latencies reuse retrieval/expansion operations and exclude translation and answer generation. Language comparison OO/EO/EE uses manually prepared English queries. Q17 retains original criteria for comparison. No profile is accepted for production based on this screening alone.

Record the Git commit used for a run. Keep the clone clean, use git pull --ff-only, and never force-reset local changes. Keep runtime data separate from version-controlled code. For final acceptance, use independent queries, verified source sections and real diagnostic logs (sanitized), negative cases and end-to-end timing.
