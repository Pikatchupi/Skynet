import csv
import json
import re
import sys
import zipfile
import subprocess
import unicodedata
from datetime import datetime
from pathlib import Path
from collections import Counter
from html.parser import HTMLParser

run = Path(sys.argv[1])
library = run / "library"  # C04-G adapter: verified local staging links

out = run / ("audit-" + datetime.now().strftime(
    "%Y%m%d-%H%M%S"
))
out.mkdir()

class HTMLText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

def normalize(text):
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"\\([_*$|`])", r"\1", text)

    if re.search(r"<(?:table|td|tr|th|br)\b", text, re.I):
        p = HTMLText()
        p.feed(text)
        text = " ".join(p.parts)

    return text

def extract(obj):
    if isinstance(obj, str):
        return normalize(obj)

    if isinstance(obj, list):
        return "\n".join(extract(v) for v in obj)

    if isinstance(obj, dict):
        return "\n".join(
            extract(obj[k])
            for k in (
                "content", "blocks", "children",
                "items", "caption", "captions",
                "footnote", "footnotes", "html", "text"
            )
            if k in obj
        )

    return ""

def words(text):
    return Counter(re.findall(
        r"\w+", normalize(text).casefold()
    ))

def technical(text):
    return Counter(re.findall(
        r"(?<!\w)(?:"
        r"[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)+"
        r"|[A-Za-z]+\$[A-Za-z0-9_$]+"
        r"|[A-Z]{2,}-\d{4,}"
        r")(?!\w)", normalize(text)
    ))

def write_json(name, data):
    (out / name).write_text(
        json.dumps(data, ensure_ascii=False, indent=2)
    )

with (run / "results.tsv").open() as f:
    rows = list(csv.DictReader(f, delimiter="\t"))

write_json("01-campaign.json", rows)

summaries = []
page_results = []
identifiers = []
table_candidates = []
evidence = []
errors = []
warnings_all = []

for row in rows:
    if row["status"] != "CONVERTED":
        continue

    name = Path(row["document"]).stem
    expected = int(row["pages"])

    print("AUDITING:", name, flush=True)

    try:
        log = (run / "logs" / (name + ".log")).read_text(
            errors="replace"
        )

        warnings = [
            line for line in log.splitlines()
            if "| WARNING" in line
        ]

        warnings_all.append({
            "document": name,
            "warnings": warnings
        })

        drops = Counter()

        for match in re.finditer(
            r"page_idx=(\d+),.*?dropped=(\d+)", log
        ):
            page, count = map(int, match.groups())
            drops[page + 1] += count

        archive = run / "outputs" / (name + ".zip")

        with zipfile.ZipFile(archive) as z:
            bad_zip = z.testzip()
            middle = json.loads(z.read("middle_json.json"))
            structured = json.loads(
                z.read("structured_content.json")
            )

        expected_ids = list(range(expected))

        middle_ok = (
            [p["page_idx"] for p in middle["pages"]]
            == expected_ids
        )

        structured_ok = (
            [p["page_idx"] for p in structured["pages"]]
            == expected_ids
        )

        native = subprocess.check_output(
            [
                "pdftotext", "-layout",
                str(library / row["document"]), "-"
            ],
            stderr=subprocess.DEVNULL
        ).decode(
            "utf-8", errors="replace"
        ).split("\f")

        if len(native) == expected + 1 and not native[-1].strip():
            native.pop()

        if len(native) != expected or not structured_ok:
            raise ValueError("Page mapping mismatch")

        pages = {
            p["page_idx"]: extract(p["blocks"])
            for p in structured["pages"]
        }

        all_ids = technical("\n".join(pages.values()))
        all_ids_folded = {x.casefold() for x in all_ids}

        types = Counter()
        doc_pages = []
        doc_ids = Counter()

        for page in structured["pages"]:
            idx = page["page_idx"]
            original = native[idx]
            converted = pages[idx]

            a = words(original)
            b = words(converted)

            count = sum(a.values())
            matched = sum((a & b).values())
            recall = matched / count if count else None

            missing = technical(original) - technical(converted)

            for token, occurrences in missing.items():

                if token in technical(converted):
                    status = "same_page_count_difference"

                elif token in all_ids:
                    status = "found_elsewhere"

                elif token.casefold() in all_ids_folded:
                    status = "case_difference"

                else:
                    status = "unresolved"

                identifiers.append({
                    "document": name,
                    "page": idx + 1,
                    "identifier": token,
                    "occurrences": occurrences,
                    "status": status
                })

                doc_ids[status] += occurrences

            for block in page["blocks"]:
                typ = block.get("type", "?")
                types[typ] += 1

                if typ != "table":
                    continue

                content = extract(block)
                candidates = []

                for token in missing:
                    pattern = (
                        r"\w*" + re.escape(token) + r"\w*"
                    )

                    for match in re.finditer(pattern, content):
                        combined = match.group()

                        if combined != token:
                            candidates.append({
                                "identifier": token,
                                "combined": combined
                            })

                if candidates:
                    table_candidates.append({
                        "document": name,
                        "page": idx + 1,
                        "bbox": block.get("bbox"),
                        "candidates": candidates,
                        "content": content
                    })

            result = {
                "document": name,
                "page": idx + 1,
                "native_words": count,
                "converted_words": sum(b.values()),
                "recall": recall,
                "missing_technical": sum(missing.values()),
                "dropped_blocks": drops[idx + 1]
            }

            doc_pages.append(result)
            page_results.append(result)

        evaluable = [
            p for p in doc_pages
            if p["native_words"] >= 30
        ]

        worst = sorted(
            evaluable, key=lambda p: p["recall"]
        )[:10]

        selected = {p["page"] for p in worst}
        selected.update(drops.keys())

        for number in sorted(selected):
            if 1 <= number <= expected:
                evidence.append({
                    "document": name,
                    "page": number,
                    "original": native[number - 1],
                    "converted": pages[number - 1]
                })

        summary = {
            "document": name,
            "pages": expected,
            "seconds": int(row["seconds"]),
            "zip_bytes": archive.stat().st_size,
            "zip_ok": bad_zip is None,
            "middle_coverage_ok": middle_ok,
            "structured_coverage_ok": structured_ok,
            "full_document": structured.get(
                "is_full_document"
            ),
            "warnings": len(warnings),
            "dropped_blocks": sum(drops.values()),
            "pages_with_drops": sum(
                value > 0 for value in drops.values()
            ),
            "tables": types["table"],
            "headings": types["paragraph_title"],
            "code": types["code"],
            "lists": types["list"],
            "element_types": dict(types),
            "evaluable_pages": len(evaluable),
            "below_95": sum(
                p["recall"] < .95 for p in evaluable
            ),
            "below_90": sum(
                p["recall"] < .90 for p in evaluable
            ),
            "below_80": sum(
                p["recall"] < .80 for p in evaluable
            ),
            "below_50": sum(
                p["recall"] < .50 for p in evaluable
            ),
            "identifier_discrepancies": dict(doc_ids)
        }

        summaries.append(summary)

    except Exception as exc:
        errors.append({
            "document": name,
            "error": repr(exc)
        })

write_json("02-summary.json", summaries)
write_json("03-pages.json", page_results)
write_json("04-identifiers.json", identifiers)
write_json("05-table-candidates.json", table_candidates)
write_json("06-page-evidence.json", evidence)
write_json("07-warnings.json", warnings_all)
write_json("08-audit-errors.json", errors)

with (out / "09-summary.tsv").open("w") as f:
    fields = [
        "document", "pages", "seconds",
        "warnings", "dropped_blocks",
        "tables", "headings", "code",
        "evaluable_pages",
        "below_95", "below_90", "below_80",
        "below_50"
    ]

    writer = csv.DictWriter(
        f, fieldnames=fields,
        delimiter="\t", extrasaction="ignore"
    )

    writer.writeheader()
    writer.writerows(summaries)

print("\n===== AUDIT FINISHED =====")
print("DOCUMENTS:", len(summaries))
print("PAGES:", sum(s["pages"] for s in summaries))
print("TABLES:", sum(s["tables"] for s in summaries))
print("IDENTIFIER_RECORDS:", len(identifiers))
print("TABLE_CANDIDATES:", len(table_candidates))
print("AUDIT_ERRORS:", len(errors))
print("OUTPUT:", out)

(run / "latest-audit").write_text(str(out) + "\n")
